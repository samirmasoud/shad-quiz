
import os
import re
import hmac

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ورود شاد | آزمون ساز</title>
<style>
body {
  font-family: Tahoma, sans-serif;
  background: #101827;
  color: #fff;
  padding: 20px;
}
main {
  max-width: 420px;
  margin: 30px auto;
  background: #1e293b;
  padding: 22px;
  border-radius: 16px;
}
input, button {
  box-sizing: border-box;
  width: 100%;
  padding: 13px;
  margin: 9px 0;
  border-radius: 9px;
  border: 1px solid #475569;
  font-size: 16px;
}
input {
  background: #0f172a;
  color: white;
}
button {
  background: #2563eb;
  color: white;
  border: 0;
}
#result {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  background: #0f172a;
  padding: 12px;
  border-radius: 9px;
}
small {
  color: #cbd5e1;
}
</style>
</head>
<body>
<main>
<h2>ورود به شاد</h2>
<p>برای شروع، شماره تلفن حساب شاد را وارد کن.</p>

<form id="loginForm">
<label>کلید مدیریتی</label>
<input id="admin" type="password" required>

<label>شماره تلفن</label>
<input id="phone" type="tel" placeholder="09123456789" required>

<label>رمز دومرحله‌ای (در صورت نیاز)</label>
<input id="passkey" type="password">

<button type="submit">درخواست کد ورود</button>
</form>

<p id="result">آماده درخواست</p>
<small>اطلاعات فقط برای درخواست فعلی استفاده می‌شود.</small>
</main>

<script>
document.getElementById("loginForm").onsubmit = async function(e) {
  e.preventDefault();

  const result = document.getElementById("result");
  result.textContent = "در حال ارسال درخواست...";

  try {
    const response = await fetch("/auth/send-code", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-admin-key": document.getElementById("admin").value
      },
      body: JSON.stringify({
        phone: document.getElementById("phone").value,
        pass_key: document.getElementById("passkey").value || null
      })
    });

    const data = await response.json();

    result.textContent =
      "کد وضعیت HTTP: " + response.status +
      "\\nپاسخ سرور:\\n" + JSON.stringify(data, null, 2);

  } catch (error) {
    result.textContent = "خطای ارتباط: " + error.message;
  }
};
</script>
</body>
</html>
"""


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
            raise HTTPException(
                400,
                "ارسال کد موفق نبود"
            )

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
            "message": "کد تأیید درخواست شد"
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            500,
            "خطا در درخواست کد ورود"
        )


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
            "ابتدا باید کد ورود درخواست شود"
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
            raise HTTPException(
                400,
                "کد تأیید نامعتبر است"
            )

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
            auth=client.auth,
            guid=client.guid,
            user_agent=client.user_agent,
            phone_number=state["phone"],
            private_key=client.private_key
        )

        device_model = os.path.basename(client.session_name)
        await client.register_device(device_model)
        await client.get_me()

        pending.pop("login", None)

        return {
            "status": "logged_in",
            "message": "ورود موفق بود و نشست ذخیره شد"
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            500,
            "خطا در تکمیل ورود"
        )
</script>
</body>
</html>
"""
