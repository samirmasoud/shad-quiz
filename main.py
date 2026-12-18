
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
    from maxrubika.client.core.cipher import Cipher

    result = {}

    methods = {
        "create_keys": Cipher.create_keys,
        "get_string_session": Shad.get_string_session,
        "constructor": Shad.__init__
    }

    for name, method in methods.items():
        try:
            result[name] = inspect.getsource(method)
        except Exception as e:
            result[name] = "ERROR: " + str(e)

    return result
