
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
    from maxrubika.client.core.cipher import Cipher

    result = {}

    targets = {
        "request": maxrubika.Messenger.request,
        "cipher_create_keys": Cipher.create_keys,
        "cipher_decrypt": Cipher.decrypt_RSA_OAEP
    }

    for name, obj in targets.items():
        try:
            result[name] = {
                "signature": str(inspect.signature(obj)),
                "source": inspect.getsource(obj)
            }
        except Exception as e:
            result[name] = str(e)

    return result
