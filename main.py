
from fastapi import FastAPI
from maxrubika import Shad
import inspect

app = FastAPI()

@app.get("/")
def home():
    return {
        "project": "Shad Quiz",
        "status": "running",
        "library": "installed"
    }

@app.get("/auth-diagnostic")
def auth_diagnostic():
    names = [
        "connect",
        "start",
        "close",
        "disconnect",
        "register_device",
        "get_public_key",
        "generate_key",
        "get_string_session",
        "send_code",
        "sign_in"
    ]

    result = {}

    for name in names:
        method = getattr(Shad, name, None)

        if method:
            result[name] = {
                "signature": str(inspect.signature(method)),
                "documentation": inspect.getdoc(method)
            }
        else:
            result[name] = "not available"

    return result
