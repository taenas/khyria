#!/usr/bin/env python3
# checker.py — KHYRIA checkers (Google / Instagram / Hi2 / Telegmail).
# Deps: requests. Runtime: python 3.10+.
import json, os, re, time, random, uuid, base64, secrets, threading, string
from datetime import datetime
from typing import Any

import requests

DEVICE_BRANDS = [
    "samsung", "Google", "Xiaomi", "OnePlus", "Nothing", "HUAWEI", "OPPO",
    "vivo", "realme", "motorola", "Sony", "Nokia", "HTC", "ASUS", "ZTE",
    "Lenovo", "TCL", "Honor", "Infinix", "Tecno", "itel", "POCO", "Redmi",
    "Apple",
]
DEVICE_MODELS = [
    "SM-G973F", "Pixel 7", "M2102J20SG", "ONEPLUS A6003", "A063",
    "SM-G991B", "SM-G998B", "SM-S908B", "SM-A536B", "SM-N986B",
    "Pixel 6", "Pixel 6a", "Pixel 7a", "Pixel 8", "Pixel 8 Pro",
    "Redmi Note 11", "Redmi Note 12", "POCO X4", "POCO F4", "Mi 11",
    "ONEPLUS A6000", "CPH2451", "RMX2001", "moto g(50)", "moto edge 20",
    "XQ-AT51", "Nokia 8.3", "LM-G900", "ASUS_I005DA", "ZTE Axon 30",
    "TCL 20", "ANY-LX1", "Infinix X6815", "TECNO KE5", "itel P661L",
    "iPhone 13", "iPhone 14", "iPhone 15", "iPhone 15 Pro Max",
    "Galaxy Tab S8", "Xiaomi Pad 6",
]
DPIS = ["160", "240", "280", "320", "360", "400", "420", "440", "450", "480", "520", "560", "640"]
RESOLUTIONS = [
    "720x1280", "720x1600", "1080x1920", "1080x2340", "1080x2400",
    "1170x2532", "1179x2556", "1440x3040", "1440x3088", "1440x3200",
    "2048x2732", "2560x1600",
]


def _rand_device():
    return (
        random.choice(DEVICE_BRANDS),
        random.choice(DEVICE_MODELS),
        random.choice(DPIS),
        random.choice(RESOLUTIONS),
        str(random.randint(9, 14)),
        str(random.randint(200, 320)),
    )


_TL_LOCK = threading.Lock()
_TL_CACHE: dict[str, Any] = {"tl": None, "at": 0.0}
_TL_TTL = 60 * 20

_REFRESH_PAYLOAD_1 = {
    "continue": "https://accounts.google.com/ManageAccount?nc=1",
    "f.req": '["AEThLlw3_SjR2r7ZvRrESUg3K4e9eBWmlOC4rULBmw9UAcZVy1db7ezAlKKPXcOeac71VE9Ducrl",null,null,null,null,0,0,"aesowns","aesowns",null,0,null,1,[],1]',
    "azt": "AFoagUUWePV-jOFGpL5c7eI9kfCfGnCl5w:1776669382039",
    "cookiesDisabled": "false",
    "deviceinfo": '[null,null,null,null,null,"IN",null,null,null,"GlifWebSignIn",null,[],null,null,null,null,1,null,0,1,"",null,null,2,2,2]',
    "gmscoreversion": "null",
    "flowName": "GlifWebSignIn",
    "checkConnection": "youtube:301",
    "checkedDomains": "youtube",
    "pstMsg": "1",
    "": "",
}

_REFRESH_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36",
    "sec-ch-ua": '"Chromium";v="139", "Not;A=Brand";v="99"',
    "x-same-domain": "1",
    "google-accounts-xsrf": "1",
    "sec-ch-ua-mobile": "?1",
    "sec-ch-ua-platform": '"Android"',
    "x-chrome-connected": "source=Chrome,eligible_for_consistency=true",
    "origin": "https://accounts.google.com",
    "x-client-data": "CP/xygE=",
    "sec-fetch-site": "same-origin",
    "sec-fetch-mode": "cors",
    "sec-fetch-dest": "empty",
    "referer": "https://accounts.google.com/createaccount?flowName=GlifWebSignIn&flowEntry=ServiceLogin",
    "accept-language": "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
    "Cookie": "__Host-GAPS=1:6oR-TWX06t3JKSEu3DqYRT_IWnQLlw:Rc9Z7lHTPNW6qMCN",
}


def _refresh_tl_once() -> str | None:
    try:
        s = requests.session()
        r = s.post(
            "https://accounts.google.com/_/signup/validatepersonaldetails",
            params={"hl": "en-GB", "_reqid": "46000", "rt": "j"},
            data=_REFRESH_PAYLOAD_1,
            headers=_REFRESH_HEADERS,
            timeout=20,
        )
        text = r.text
        if text.startswith(")]}'"):
            text = text[4:]
        data = json.loads(text)
        tl_1 = data[0][1][2]

        payload2 = {
            "continue": "https://accounts.google.com/ManageAccount?nc=1",
            "f.req": '["TL:' + tl_1 + '",2015,4,15,2,null,null,0,null,null,0,0]',
            "azt": "AFoagUUWePV-jOFGpL5c7eI9kfCfGnCl5w:1776669382039",
            "cookiesDisabled": "false",
            "deviceinfo": '[null,null,null,null,null,"IN",null,null,null,"GlifWebSignIn",null,[],null,null,null,null,1,null,0,1,"",null,null,2,2,2]',
            "gmscoreversion": "null",
            "flowName": "GlifWebSignIn",
            "checkConnection": "youtube:301",
            "checkedDomains": "youtube",
            "pstMsg": "1",
            "": "",
        }
        headers2 = dict(_REFRESH_HEADERS)
        headers2["referer"] = (
            "https://accounts.google.com/signup/v2/birthdaygender"
            "?flowName=GlifWebSignIn&flowEntry=ServiceLogin&TL=" + tl_1
        )
        r2 = s.post(
            "https://accounts.google.com/_/signup/validatepersonaldetails",
            params={"hl": "en-GB", "TL": tl_1, "_reqid": "346000", "rt": "j"},
            data=payload2,
            headers=headers2,
            timeout=20,
        )
        text2 = r2.text
        if text2.startswith(")]}'"):
            text2 = text2[4:]
        data2 = json.loads(text2)
        tl = data2[0][0][4].split("TL:")[1]
        return tl
    except Exception:
        return None


class GoogleChecker:
    def __init__(self):
        self._session = requests.session()

    def ensure_tl(self, attempts: int = 3) -> bool:
        with _TL_LOCK:
            fresh = _TL_CACHE["tl"] and (time.time() - _TL_CACHE["at"] < _TL_TTL)
            if fresh:
                return True
            for _ in range(attempts):
                tl = _refresh_tl_once()
                if tl:
                    _TL_CACHE["tl"] = tl
                    _TL_CACHE["at"] = time.time()
                    return True
                time.sleep(3)
            return False

    def check_availability(self, email: str) -> str:
        if not self.ensure_tl():
            return "bad"
        usr = email.split("@")[0]
        tl = _TL_CACHE["tl"]
        params = {"hl": "en-GB", "TL": tl, "_reqid": "446000", "rt": "j"}
        payload = {
            "continue": "https://accounts.google.com/ManageAccount?nc=1",
            "f.req": '["TL:' + tl + '","' + usr + '",0,0,1,null,1,2464]',
            "azt": "AFoagUUWePV-jOFGpL5c7eI9kfCfGnCl5w:1776669382039",
            "cookiesDisabled": "false",
            "deviceinfo": '[null,null,null,null,null,"IN",null,null,null,"GlifWebSignIn",null,[],null,null,null,null,1,null,0,1,"",null,null,2,2,2]',
            "gmscoreversion": "null",
            "flowName": "GlifWebSignIn",
            "checkConnection": "youtube:301",
            "checkedDomains": "youtube",
            "pstMsg": "1",
            "": "",
        }
        headers = dict(_REFRESH_HEADERS)
        headers["referer"] = (
            "https://accounts.google.com/signup/v2/createusername"
            "?flowName=GlifWebSignIn&flowEntry=ServiceLogin&TL=" + tl
        )
        try:
            r = self._session.post(
                "https://accounts.google.com/_/signup/usernameavailability",
                params=params, data=payload, headers=headers, timeout=15,
            )
            if '"gf.uar",1' in r.text:
                return "good"
            return "bad"
        except Exception:
            return "bad"


_IG_LOCK = threading.Lock()
_IG_TOKENS: dict[str, Any] = {"csrf": None, "lsd": None, "at": 0.0}
_IG_TTL = 60 * 20

_FALLBACK_CSRF = "sq5XaD6RSA9C59VYGx7VnAhvCoEx6rPz"
_FALLBACK_LSD = "_buLoxfOOT3eDBXjGXlmn9"

DOC_IDS = ["29609640381972919", "28036671149327607", "26672929172408668"]
ID_RANGES = [
    (1500000000, 3000000000), (3000000000, 6000000000),
    (6000000000, 11000000000), (11000000000, 20000000000),
    (20000000000, 43464475395), (43464475395, 50289297647),
    (50289297647, 57464707082), (57464707082, 64000000000),
    (64000000000, 75000000000),
]
UA_DESKTOP = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36"
)
SKIP_UNDERSCORE = True


class InstagramChecker:
    def __init__(self):
        self.session = requests.session()

    def _refresh_tokens_once(self) -> bool:
        try:
            headers = {
                "User-Agent": UA_DESKTOP,
                "x-ig-app-id": "936619743392459",
                "origin": "https://www.instagram.com",
                "referer": "https://www.instagram.com/",
            }
            r = self.session.get("https://www.instagram.com/", headers=headers, timeout=15)
            csrf = r.cookies.get("csrftoken", "")
            m = re.search(r'"LSD",\[\],\{"token":"([^"]+)"', r.text)
            lsd = m.group(1) if m else None
            if csrf and lsd:
                _IG_TOKENS["csrf"] = csrf
                _IG_TOKENS["lsd"] = lsd
                _IG_TOKENS["at"] = time.time()
                return True
        except Exception:
            pass
        return False

    def _load_tokens(self) -> tuple[str, str]:
        with _IG_LOCK:
            if (_IG_TOKENS["csrf"] and _IG_TOKENS["lsd"]
                    and time.time() - _IG_TOKENS["at"] < _IG_TTL):
                return _IG_TOKENS["csrf"], _IG_TOKENS["lsd"]
            for _ in range(2):
                if self._refresh_tokens_once():
                    return _IG_TOKENS["csrf"], _IG_TOKENS["lsd"]
                time.sleep(2)
            return _FALLBACK_CSRF, _FALLBACK_LSD

    def _ensure_tokens(self) -> bool:
        self._load_tokens()
        return True

    def get_user_data(self, user_id: int) -> dict | None:
        csrf, lsd = self._load_tokens()
        cookies = {"rur": "PRN%2C17841437401570337%2C1796697361%3A01ff3ae6d38b6afe5f333b3e6fe36589d24440519fece09a1b5d624c9b7007f229d20c42"}
        headers = {
            "User-Agent": UA_DESKTOP,
            "Content-Type": "application/x-www-form-urlencoded",
            "x-bloks-version-id": "f0fd53409d7667526e529854656fe20159af8b76db89f40c333e593b51a2ce10",
            "x-ig-app-id": "936619743392459",
            "x-fb-lsd": lsd,
            "sec-ch-prefers-color-scheme": "dark",
            "x-csrftoken": csrf,
            "origin": "https://www.instagram.com",
            "sec-fetch-site": "same-origin",
        }
        payload = {
            "lsd": lsd,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "PolarisProfilePageContentQuery",
            "variables": (
                '{"enable_integrity_filters":true,"id":"' + str(user_id) +
                '","__relay_internal__pv__PolarisCannesGuardianExperienceEnabledrelayprovider":true,'
                '"__relay_internal__pv__PolarisCASB976ProfileEnabledrelayprovider":false,'
                '"__relay_internal__pv__PolarisProfileInformTreatmentBannerEnabledrelayprovider":false,'
                '"__relay_internal__pv__PolarisWebSchoolsEnabledrelayprovider":false,'
                '"__relay_internal__pv__PolarisProfileRingsGradientEnabledrelayprovider":true,'
                '"__relay_internal__pv__PolarisDSA16EntrypointEnabledrelayprovider":false,'
                '"__relay_internal__pv__PolarisRepostsConsumptionEnabledrelayprovider":true,'
                '"__relay_internal__pv__PolarisShortDramaEnabledrelayprovider":true}'
            ),
            "server_timestamps": "true",
            "doc_id": random.choice(DOC_IDS),
        }
        try:
            r = self.session.post(
                "https://www.instagram.com/api/graphql",
                headers=headers, data=payload, cookies=cookies, timeout=15,
            )
            text = r.text
            if text.startswith("for"):
                text = text[9:]
            j = json.loads(text)
            user = j.get("data", {}).get("user", {}) or {}
            username = user.get("username")
            pk_id = user.get("pk")
            followers = user.get("follower_count", 0) or 0
            bio = (user.get("biography") or "").lower()
            if (username and pk_id and followers >= 1
                    and not (SKIP_UNDERSCORE and "_" in username)
                    and len(username) >= 10
                    and "threads" not in bio):
                return user
        except Exception:
            pass
        return None

    def check_email(self, email: str) -> bool:
        url = "https://i.instagram.com/api/v1/bloks/async_action/com.bloks.www.caa.ar.search.async/"
        device = str(uuid.uuid4())
        family = str(uuid.uuid4())
        android = "android-" + secrets.token_hex(8)
        bloks_versioning_id = "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b"
        bloks_version = bloks_versioning_id
        payload = {
            "params": (
                '{"client_input_params":{"aac":"{\\"aac_init_timestamp\\":' +
                str(int(time.time())) +
                ',\\"aacjid\\":\\"' + str(uuid.uuid4()) +
                '\\",\\"aaccs\\":\\"' + secrets.token_urlsafe(32) +
                '\\"}","flash_call_permissions_status":{"READ_PHONE_STATE":"PERMANENTLY_DENIED","READ_CALL_LOG":"DENIED","ANSWER_PHONE_CALLS":"DENIED"},'
                '"was_headers_prefill_available":0,"network_bssid":null,"sfdid":"",'
                '"fetched_email_token_list":{},"search_query":"' + email +
                '","auth_secure_device_id":"","ig_oauth_token":[],"cloud_trust_token":null,'
                '"was_headers_prefill_used":0,"sso_accounts_auth_data":[],"encrypted_msisdn":"",'
                '"device_network_info":null,"text_input_id":"akyuf0:61","zero_balance_state":null,'
                '"android_build_type":"release","accounts_list":[],"is_oauth_without_permission":0,'
                '"ig_android_qe_device_id":"' + device +
                '","gms_incoming_call_retriever_eligibility":"client_not_supported",'
                '"search_screen_type":"email_or_username","is_whatsapp_installed":1,'
                '"lois_settings":{"lois_token":""},"ig_vetted_device_nonce":null,'
                '"headers_infra_flow_id":"","fetched_email_list":[]},'
                '"server_params":{"event_request_id":"' + str(uuid.uuid4()) +
                '","is_from_logged_out":0,"layered_homepage_experiment_group":null,'
                '"device_id":"' + android + '","login_surface":"login_home",'
                '"waterfall_id":"' + str(uuid.uuid4()) +
                '","INTERNAL__latency_qpl_instance_id":6.3987980400102E13,'
                '"is_platform_login":0,"context_data":"","login_entry_point":"logged_out",'
                '"INTERNAL__latency_qpl_marker_id":36707139,"family_device_id":"' + family +
                '","offline_experiment_group":"caa_iteration_v3_perf_ig_4",'
                '"access_flow_version":"pre_mt_behavior","is_from_logged_in_switcher":0,'
                '"qe_device_id":"' + device + '"}}'
            ),
            "bk_client_context": '{"bloks_version":"' + bloks_version + '","styles_id":"instagram"}',
            "bloks_versioning_id": bloks_versioning_id,
        }
        headers = {
            "User-Agent": "Instagram 370.1.0.43.96 Android (34/14; 450dpi; 1080x2207; samsung; SM-A235F; a23; qcom; en_IN; 704872281)",
            "accept-language": "en-IN, en-US",
            "x-bloks-version-id": bloks_versioning_id,
            "x-fb-friendly-name": "IgApi: bloks/async_action/com.bloks.www.caa.ar.search.async/",
            "x-ig-android-id": android,
            "x-ig-app-id": "567067343352427",
            "x-ig-app-locale": "en_IN",
            "x-ig-client-endpoint": "com.bloks.www.caa.ar.search",
            "x-ig-device-id": device,
            "x-ig-family-device-id": family,
            "x-ig-timezone-offset": str(int(datetime.now().astimezone().utcoffset().total_seconds())),
            "x-mid": base64.urlsafe_b64encode(secrets.token_bytes(18)).decode().rstrip("="),
            "x-pigeon-rawclienttime": str(time.time()),
            "x-pigeon-session-id": f"UFS-{uuid.uuid4()}-0",
        }
        try:
            r = requests.post(url, data=payload, headers=headers, timeout=15)
            return email in r.text
        except Exception:
            return False

    def masked_recovery(self, username: str) -> str | None:
        try:
            url = "https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/"
            headers = {
                "User-Agent": "Instagram 370.1.0.43.96 Android",
                "x-csrftoken": "missing",
                "accept-language": "en-IN, en-US",
                "Content-Type": "application/x-www-form-urlencoded",
                "x-ig-app-id": "936619743392459",
                "x-requested-with": "XMLHttpRequest",
                "origin": "https://www.instagram.com",
                "referer": "https://www.instagram.com/accounts/password/reset/",
            }
            data = {"email_or_username": username, "flow": "fxcal"}
            r = self.session.post(url, data=data, headers=headers, timeout=15)
            j = r.json()
            if j.get("status") == "ok":
                return j.get("obfuscated_email") or j.get("contact_point")
        except Exception:
            pass
        return None


def pk_to_year(pk: Any) -> str:
    ranges = [
        (1, 5000000, 2010), (5000001, 17750000, 2011),
        (17750001, 279760000, 2012), (279760001, 900990000, 2013),
        (900990001, 1629010000, 2014), (1629010001, 2369359761, 2015),
        (2369359762, 4239516754, 2016), (4239516755, 6345108209, 2017),
        (6345108210, 10016232395, 2018), (10016232396, 27238602159, 2019),
        (27238602160, 43464475395, 2020), (43464475395, 50289297647, 2021),
        (50289297647, 57464707082, 2022), (57464707082, 63313426938, 2023),
        (63313426938, 70134323896, 2024), (70313426938, 78313496938, 2025),
    ]
    try:
        pk = int(pk)
        for lo, hi, y in ranges:
            if lo <= pk <= hi:
                return str(y)
    except Exception:
        pass
    return "Unknown"


def _get_recaptcha_token() -> str:
    try:
        s = requests.Session()
        s.headers.update({
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://hi2.in/api/custom",
            "Content-Type": "application/x-www-form-urlencoded",
        })
        r = s.get(
            "https://www.google.com/recaptcha/api2/anchor?ar=1"
            "&k=6LfEUPkgAAAAAKTgbMoewQkWBEQhO2VPL4QviKct"
            "&co=aHR0cHM6Ly9oaTIuaW46NDQz&hl=en"
            "&v=XrIDux0s7SoNe6_IHkjGC92W&size=invisible",
            timeout=15,
        )
        if 'recaptcha-token" value="' in r.text:
            return r.text.split('recaptcha-token" value="')[1].split('"')[0]
        r2 = s.get(
            "https://www.google.com/recaptcha/enterprise/anchor?v={}&reason=q"
            "&c={}&k=6LfEUPkgAAAAAKTgbMoewQkWBEQhO2VPL4QviKct"
            "&co=aHR0cHM6Ly9oaTIuaW46NDQz&hl=en&size=invisible"
            .format(random.randint(100000, 999999), random.randint(100000, 999999)),
            timeout=15,
        )
        if 'resp","' in r2.text:
            return r2.text.split('resp","')[1].split('"')[0]
        return ""
    except Exception:
        return ""


def _instagram_search(email: str, token: str) -> str:
    brand, model, dpi, res, android, ig_ver = _rand_device()
    ua = ("Instagram {}.0.0.{} Android ({}; {}dpi; {}; {}; {}; en_US)"
          .format(ig_ver, ig_ver, android, dpi, model, res, brand))
    headers = {
        "User-Agent": ua,
        "accept-language": "en-IN, en-US",
        "x-bloks-version-id": "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b",
        "x-fb-friendly-name": "IgApi: bloks/async_action/com.bloks.www.caa.ar.search.async/",
        "x-ig-android-id": str(uuid.uuid4()),
        "x-ig-app-id": "567067343352427",
        "x-ig-app-locale": "en_IN",
        "x-ig-device-id": str(uuid.uuid4()),
        "x-ig-family-device-id": str(uuid.uuid4()),
        "x-ig-timezone-offset": str(random.randint(-43200, 43200)),
        "x-mid": str(uuid.uuid4()),
        "x-pigeon-rawclienttime": str(int(time.time() * 1000)),
        "x-pigeon-session-id": str(uuid.uuid4()),
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    }
    payload = {
        "params": {
            "bk_client_context": "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b",
            "bloks_versioning_id": "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b",
            "client_input_params": {
                "search_query": email,
                "email_or_username": email,
                "ig_oauth_token": token,
                "cloud_trust_token": token,
                "device_id": str(uuid.uuid4()),
                "family_device_id": str(uuid.uuid4()),
            },
            "server_params": {},
        },
        "bloks_version": "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b",
        "styles_id": "5e47baf35c5a270b44c8906c8b99063564b30ef69779f3dee0b828bee2e4ef5b",
    }
    try:
        r = requests.post(
            "https://i.instagram.com/api/v1/bloks/async_action/com.bloks.www.caa.ar.search.async/",
            headers=headers, json=payload, timeout=20,
        )
        return r.text
    except Exception:
        return ""


class Hi2Checker:
    def check_available(self, email: str) -> bool:
        try:
            s = requests.Session()
            token = _get_recaptcha_token()
            headers = {
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json, text/plain, */*",
                "authorization": "Basic bnVsbA==",
                "Content-Type": "application/x-www-form-urlencoded",
            }
            data = {
                "domain": email.split("@")[0],
                "prefix": email.split("@")[1] if "@" in email else "",
                "recaptcha": token,
            }
            r = s.post("https://hi2.in/api/custom", headers=headers, data=data, timeout=20)
            return "already taken" not in r.text.lower()
        except Exception:
            return False


class TelegmailChecker:
    def __init__(self, _insta=None):
        self._insta = _insta

    def check_available(self, email: str) -> bool:
        token = _get_recaptcha_token()
        resp = _instagram_search(email, token)
        if resp and ("taken" in resp.lower() or "error" in resp.lower()):
            return False
        return True


_ALPHA = string.ascii_lowercase
def generate_email(domain: str) -> str:
    name = "".join(random.choice(_ALPHA) for _ in range(random.randint(6, 10)))
    return f"{name}@{domain}"
