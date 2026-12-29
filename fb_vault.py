#!/usr/bin/env python3
# fb_vault.py — Facebook token acquisition + PHP page-creation runner.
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

_PLACEHOLDER_RE = re.compile(r"<<<([A-Z_]+)>>>")


def _find_placeholders(src: str) -> list[str]:
    return sorted(set(_PLACEHOLDER_RE.findall(src)))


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


def _esc(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$")


def _prepare_php(src: str, token: str, name: str) -> str:
    for var, val in (("token", _esc(token)), ("full_name", _esc(name))):
        pattern = re.compile(r'\$' + var + r'\s*=\s*".*?";')
        src, n = pattern.subn(f'${var} = "{val}";', src, count=1)
        if n == 0:
            pattern2 = re.compile(r"\$" + var + r"\s*=\s*'.*?';")
            src, n = pattern2.subn(f'${var} = "{val}";', src, count=1)
        if n == 0:
            raise RuntimeError(f"no ${var} assignment found in PHP template")

    fresh_trace = str(uuid.uuid4())
    src = re.sub(
        r"\$postFields\['client_trace_id'\]\s*=\s*'[^']*';",
        f"$postFields['client_trace_id'] = '{fresh_trace}';",
        src, count=1,
    )

    holes = _find_placeholders(src)
    if holes:
        raise RuntimeError(
            "PHP template still has unresolved placeholders: " + ", ".join(holes)
        )
    return src


def _extract_toast(out: str) -> str | None:
    for pat in (
        r'Toast,\s*\\+"((?:\\.|[^"\\])*?)\\+"',
        r'Toast,\s*"((?:\\.|[^"\\])*?)"',
    ):
        m = re.search(pat, out)
        if m:
            return m.group(1).replace('\\"', '"').replace("\\\\", "\\").strip()
    return None


def classify_php(out: str) -> tuple[str, str]:
    low = out.lower()
    if "malformed access token" in low or '"code":190' in low:
        return "token", "MALFORMED / EXPIRED ACCESS TOKEN (CODE 190)"

    toast = _extract_toast(out)
    if toast:
        tl = toast.lower()
        if "can't create" in tl or "cannot create" in tl:
            return "blocked", toast
        if "created" in tl and "page" in tl:
            return "created", toast
        if "error" in tl or "fail" in tl or "denied" in tl:
            return "failed", toast
        return "unverified", toast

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

    tail = out.strip().splitlines()[-1] if out.strip() else "NO OUTPUT"
    return "unknown", tail[:140]


def run_create_page(token: str, name: str) -> dict:
    if not PHP_TEMPLATE_PATH.exists():
        return {
            "state": "failed",
            "msg": f"php template not found at {PHP_TEMPLATE_PATH}",
            "token": token,
            "name": name,
        }

    try:
        source = PHP_TEMPLATE_PATH.read_text(encoding="utf-8", errors="ignore")
        source = _prepare_php(source, token, name)
    except Exception as e:
        return {"state": "failed", "msg": f"prepare: {e}", "token": token, "name": name}

    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", suffix=".php",
            dir=str(PHP_TEMPLATE_PATH.parent), delete=False,
        ) as f:
            f.write(source)
            tmp = Path(f.name)
        proc = subprocess.run(
            [PHP_BIN, str(tmp)], capture_output=True, text=True, timeout=90,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    except FileNotFoundError:
        return {"state": "failed", "msg": f"php not found ({PHP_BIN})",
                "token": token, "name": name}
    except subprocess.TimeoutExpired:
        return {"state": "failed", "msg": "php timeout (90s)",
                "token": token, "name": name}
    except Exception as e:
        return {"state": "failed", "msg": f"{type(e).__name__}: {e}",
                "token": token, "name": name}
    finally:
        if tmp:
            try:
                tmp.unlink()
            except Exception:
                pass

    state, msg = classify_php(out)
    return {"state": state, "msg": msg, "token": token, "name": name}
