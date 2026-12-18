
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
    import maxrubika

    result = {}

    result["messenger_methods"] = [
        name for name, obj in inspect.getmembers(maxrubika.Messenger)
        if name in ["request", "connect", "start"]
    ]

    try:
        from maxrubika.client.core.cipher import Cipher

        result["cipher"] = {
            "create_keys": inspect.getsource(Cipher.create_keys),
            "decrypt": inspect.getsource(Cipher.decrypt_RSA_OAEP)
        }
    except Exception as e:
        result["cipher_error"] = str(e)

    try:
        result["request_source"] = inspect.getsource(
            getattr(maxrubika.Messenger, "request")
        )
    except Exception as e:
        result["request_error"] = str(e)

    
    return result
