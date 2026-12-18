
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
    import importlib

    modules = [
        "maxrubika.client.base.send_code",
        "maxrubika.client.base.sign_in",
        "maxrubika.client.base.connect"
    ]

    result = {}

    for module_name in modules:
        try:
            module = importlib.import_module(module_name)

            for name, cls in inspect.getmembers(module, inspect.isclass):
                if cls.__module__ == module_name:
                    result[name] = {
                        "signature": str(inspect.signature(cls)),
                        "source": inspect.getsource(cls)
                    }

        except Exception as e:
            result[module_name] = str(e)

    return result
