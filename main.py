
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
    import inspect
    from maxrubika.client.base.send_code import send_code
    from maxrubika.client.base.sign_in import sign_in
    from maxrubika.client.base.connect import connect

    methods = {
        "send_code": send_code,
        "sign_in": sign_in,
        "connect": connect
    }

    result = {}

    for name, method in methods.items():
        try:
            result[name] = inspect.getsource(method)
        except Exception as e:
            result[name] = "ERROR: " + str(e)

    return result
