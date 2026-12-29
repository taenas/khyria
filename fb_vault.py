#!/usr/bin/env python3
# fb_vault.py — Facebook token acquisition + PHP page-creation runner.
# Page-creation logic mirrors khyria.py 1:1 (prepare_source / run_php / classify).
# Deps: requests. Runtime: python 3.10+.
import os, re, subprocess, tempfile, uuid
from pathlib import Path

import requests

ENDPOINT  = "https://b-api.facebook.com/method/auth.login"
APP_TOKEN = "350685531728|62f8ce9f74b12f84c123cc23437a4a32"
SIG       = "3f555f99fb61fcd7aa0c44f58f522ef6"
HEADERS   = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10)",
    "Content-Type": "application/x-www-form-urlencoded",
}

PHP_TEMPLATE_PATH = Path(os.environ.get("KHYRIA_PHP", "create-fb-page.php"))
PHP_BIN = os.environ.get("KHYRIA_PHP_BIN", "php")


# ──────────────────────────────────────────────────────────────────────────────
# token getter (same auth.login call as yuennix / khyria_token_getter.py)
# ──────────────────────────────────────────────────────────────────────────────
def get_fb_token(email: str, password: str) -> dict:
    payload = {
        "email": email,
        "password": password,
        "access_token": APP_TOKEN,
        "format": "JSON",
        "sdk_version": "2",
        "generate_session_cookies": "1",
        "locale": "en_US",
        "sig": SIG,
    }
    try:
        r = requests.post(ENDPOINT, headers=HEADERS, data=payload, timeout=30)
        data = r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

    if "access_token" not in data:
        return {
            "ok": False,
            "error": data.get("error_msg") or data.get("error") or "login failed",
        }

    cookies = data.get("session_cookies") or []
    cookie_str = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
    c_user = next((c["value"] for c in cookies if c["name"] == "c_user"), None)
    datr   = next((c["value"] for c in cookies if c["name"] == "datr"), None)
    appstate = [{
        "key": c["name"],
        "value": c["value"],
        "domain": ".facebook.com",
        "path": "/",
        "secure": False,
        "httpOnly": False,
    } for c in cookies]

    return {
        "ok": True,
        "uid": email,
        "token": data["access_token"],
        "cookie": cookie_str,
        "c_user": c_user,
        "datr": datr,
        "appstate": appstate,
    }


# ──────────────────────────────────────────────────────────────────────────────
# PHP patching — verbatim from khyria.py
# ──────────────────────────────────────────────────────────────────────────────
def _esc(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$")


def prepare_source(src: str, token: str, name: str) -> str:
    # strip exit/die that may sit right after var_dump(...)
    lines = src.splitlines()
    kept = []
    prev_dump = False
    for l in lines:
        if "var_dump(" in l:
            l = re.sub(r';\s*(exit|die)\s*(\([^)]*\))?\s*;?', ';', l)
            l = re.sub(r'\b(exit|die)\s*(\([^)]*\))?\s*;?', '', l)
            prev_dump = True
        else:
            if prev_dump and re.match(r'^\s*(exit|die)\b', l):
                prev_dump = False
                continue
            prev_dump = False
        kept.append(l)
    src = "\n".join(kept)

    for var, val in (("token", _esc(token)), ("full_name", _esc(name))):
        p1 = re.compile(r'\$' + var + r'\s*=\s*".*?";')
        src2, n = p1.subn(lambda m, v=val, k=var: f'${k} = "{v}";', src, count=1)
        if n == 0:
            p2 = re.compile(r"\$" + var + r"\s*=\s*'.*?';")
            src2, n = p2.subn(lambda m, v=val, k=var: f'${k} = "{v}";', src, count=1)
        src = src2
        if n == 0:
            raise RuntimeError(f"NO ${var.upper()} = LINE FOUND IN PHP")

    # fresh trace id — handles array literal `'client_trace_id' => '...'`
    # and any leftover placeholder <<<CLIENT_TRACE_ID>>>
    fresh = str(uuid.uuid4())
    src = re.sub(
        r"'client_trace_id'\s*=>\s*'[^']*'",
        f"'client_trace_id' => '{fresh}'", src, count=1,
    )
    src = src.replace("<<<CLIENT_TRACE_ID>>>", fresh)

    return src


def run_php(php_path: Path, src: str) -> str:
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", suffix=".php",
            dir=str(php_path.parent), delete=False,
        ) as f:
            f.write(src)
            tmp = Path(f.name)
        proc = subprocess.run(
            [PHP_BIN, str(tmp)], capture_output=True, text=True, timeout=90,
        )
        return (proc.stdout or "") + "\n" + (proc.stderr or "")
    finally:
        if tmp:
            try:
                tmp.unlink()
            except Exception:
                pass


# ──────────────────────────────────────────────────────────────────────────────
# classification — verbatim from khyria.py
# ──────────────────────────────────────────────────────────────────────────────
def extract_toast(out: str):
    m = re.search(r'Toast,\s*\\+"((?:\\.|[^"\\])*?)\\+"', out)
    if not m:
        m = re.search(r'Toast,\s*"((?:\\.|[^"\\])*?)"', out)
    if m:
        return m.group(1).replace('\\"', '"').replace("\\\\", "\\").strip()
    return None


def classify(out: str):
    low = out.lower()

    if "malformed access token" in low or '"code":190' in low:
        return "token", "MALFORMED / EXPIRED ACCESS TOKEN (CODE 190)"

    toast = extract_toast(out)
    if toast:
        tl = toast.lower()
        if "can't create" in tl or "cannot create" in tl:
            return "blocked", toast
        if "created" in tl and "page" in tl:
            return "created", toast
        if "error" in tl or "fail" in tl or "denied" in tl:
            return "failed", toast
        return "unverified", toast

    m = re.search(r"Can't Create Page[^\\\"\n]*", out)
    if m:
        return "blocked", m.group(0).strip()
    if "cannot create page" in low:
        return "blocked", "CANNOT CREATE PAGE"

    if "oauthexception" in low and "token" in low:
        mm = re.search(r'"message"\s*:\s*"([^"]+)"', out)
        return "token", mm.group(1) if mm else "OAUTH EXCEPTION"

    if "fb_bloks_action" in out and '"data"' in out:
        return "created", "MUTATION RETURNED DATA, NO ERROR TOAST"

    mm = re.search(r'"message"\s*:\s*"([^"]+)"', out)
    if mm:
        return "failed", mm.group(1)[:140]

    if "Page created successfully!" in out:
        return "unverified", "PHP SUCCESS ECHO (UNRELIABLE — VERIFY IN APP)"

    tail = out.strip().splitlines()[-1] if out.strip() else "NO OUTPUT"
    return "unknown", tail[:140]


# ──────────────────────────────────────────────────────────────────────────────
# public entry — used by server.py /api/vault/page/step
# ──────────────────────────────────────────────────────────────────────────────
def run_create_page(token: str, name: str) -> dict:
    if not PHP_TEMPLATE_PATH.exists():
        return {"state": "failed", "msg": f"php template not found at {PHP_TEMPLATE_PATH}"}

    try:
        base_src = PHP_TEMPLATE_PATH.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        return {"state": "failed", "msg": f"cannot read php: {e}"}

    try:
        src = prepare_source(base_src, token, name)
        out = run_php(PHP_TEMPLATE_PATH, src)
        state, msg = classify(out)
    except FileNotFoundError:
        return {"state": "failed", "msg": f"php not found ({PHP_BIN})"}
    except subprocess.TimeoutExpired:
        return {"state": "failed", "msg": "php timeout (90s)"}
    except Exception as e:
        return {"state": "failed", "msg": f"LOCAL: {type(e).__name__}: {e}"}

    return {"state": state, "msg": msg}
