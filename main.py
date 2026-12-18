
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
        "send_code",
        "sign_in",
        "get_string_session",
        "get_me"
    ]

    result = {
        "constructor": str(inspect.signature(Shad)),
        "methods": {}
    }

    for name in names:
        method = getattr(Shad, name, None)

        if method:
            result["methods"][name] = {
                "signature": str(inspect.signature(method)),
                "documentation": inspect.getdoc(method)
            }
        else:
            result["methods"][name] = "not available"

    return result
