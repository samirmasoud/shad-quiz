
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

@app.get("/auth-source")
def auth_source():
    result = {}

    for name in ["start", "send_code", "sign_in"]:
        method = getattr(Shad, name, None)

        if method:
            try:
                result[name] = inspect.getsource(method)
            except Exception as e:
                result[name] = str(e)

    return result
