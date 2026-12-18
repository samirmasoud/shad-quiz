
import os
import re
import hmac
import time
import aiohttp
from urllib.parse import urlsplit

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from maxrubika import Shad
from maxrubika.client.core.cipher import Cipher

app = FastAPI(title="Shad Quiz")

pending = {}


class SendCodeInput(BaseModel):
    phone: str
    pass_key: str | None = None


class VerifyCodeInput(BaseModel):
    code: str


def check_admin(key):
    saved = os.getenv("ADMIN_KEY")
    if not saved or not key or not hmac.compare_digest(key, saved):
        raise HTTPException(401, "دسترسی غیرمجاز")


def get_value(obj, name, default=None):
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def normalize_phone(phone):
    phone = phone.translate(str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹", "0123456789"
    ))
    phone = re.sub(r"[\s\-\.\(\)\+]", "", phone)

    if phone.startswith("00"):
        phone = phone[2:]
    if phone.startswith("0"):
        phone = "98" + phone[1:]
    elif phone.startswith("9") and not phone.startswith("98"):
        phone = "98" + phone

    if not re.fullmatch(r"\d{7,15}", phone):
        raise HTTPException(400, "شماره تلفن معتبر نیست")

    return phone


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {"status": "running"}


@app.post("/auth/send-code")
async def send_login_code(
    data: SendCodeInput,
    x_admin_key: str = Header(None)
):
    check_admin(x_admin_key)
    phone = normalize_phone(data.phone)

    try:
        client = Shad(
            "shad_quiz",
            platform="shad_web",
            api_version=6,
            show_welcome=False
        )

        await client.connect()

        result = await client.send_code(
            phone_number=phone,
            pass_key=data.pass_key
        )

        status = get_value(result, "status")

        if status == "SendPassKey":
            pending["login"] = {
                "client": client,
                "phone": phone
            }
            return {
                "status": "pass_key_required",
                "message": "رمز دومرحله‌ای لازم است"
            }

        if status != "OK":
            raise HTTPException(400, "ارسال کد موفق نبود")

        public_key, private_key = Cipher.create_keys()

        pending["login"] = {
            "client": client,
            "phone": phone,
            "phone_code_hash": get_value(
                result, "phone_code_hash"
            ),
            "public_key": public_key,
            "private_key": private_key
        }

        return {
            "status": "code_sent",
            "message": "درخواست کد ورود ثبت شد"
        }

    except HTTPException:
        raise
    except Exception as e:
        print("SEND CODE ERROR:", repr(e))
        raise HTTPException(500, "خطا در درخواست کد ورود")


@app.post("/auth/verify-code")
async def verify_login_code(
    data: VerifyCodeInput,
    x_admin_key: str = Header(None)
):
    check_admin(x_admin_key)

    state = pending.get("login")

    if not state or not state.get("phone_code_hash"):
        raise HTTPException(
            400,
            "ابتدا باید درخواست کد ورود موفق باشد"
        )

    client = state["client"]

    try:
        result = await client.sign_in(
            phone_number=state["phone"],
            phone_code=data.code,
            phone_code_hash=state["phone_code_hash"],
            public_key=state["public_key"]
        )

        status = get_value(result, "status")

        if status != "OK":
            raise HTTPException(400, "کد تأیید پذیرفته نشد")

        auth = Cipher.decrypt_RSA_OAEP(
            state["private_key"],
            get_value(result, "auth")
        )

        client.auth = auth
        client.key = Cipher.passphrase(auth)
        client.decode_auth = Cipher.decode_auth(auth)
        client.private_key = state["private_key"]

        from Crypto.PublicKey import RSA
        from Crypto.Signature import pkcs1_15

        client.import_key = pkcs1_15.new(
            RSA.import_key(client.private_key.encode())
        )

        client.session.insert(
            phone_number=state["phone"],
            auth=client.auth,
            guid=get_value(result, "user_guid"),
            user_agent=client.user_agent,
            private_key=client.private_key
        )

        device_model = os.path.basename(client.session_name)
        await client.register_device(device_model)
        await client.get_me()

        pending.pop("login", None)

        return {
            "status": "logged_in",
            "message": "ورود تکمیل شد"
        }

    except HTTPException:
        raise
    except Exception as e:
        print("VERIFY CODE ERROR:", repr(e))
        raise HTTPException(500, "خطا در تکمیل ورود")
@app.get("/network-check")
async def network_check(
    x_admin_key: str = Header(None)
):
    check_admin(x_admin_key)

    url = "https://shgetdcmess.iranlms.ir/"
    started = time.perf_counter()

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:
            async with session.get(url) as response:
                result = {
                    "status": response.status,
                    "elapsed_seconds": round(
                        time.perf_counter() - started, 2
                    ),
                    "content_type": response.headers.get(
                        "Content-Type"
                    )
                }

                try:
                    data = await response.json(
                        content_type=None
                    )
                    api_list = data.get(
                        "data", {}
                    ).get("API", {})

                    result["api_servers"] = [
                        urlsplit(x).hostname
                        for x in api_list.values()
                        if isinstance(x, str)
                    ]
                except Exception:
                    result["json_received"] = False

                return result

    except Exception as e:
        return {
            "status": "connection_failed",
            "error_type": type(e).__name__,
            "elapsed_seconds": round(
                time.perf_counter() - started, 2
            )
        }
