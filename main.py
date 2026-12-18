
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

    module_name = "maxrubika.client.core.session"
    module = importlib.import_module(module_name)

    result = {}

    for name, cls in inspect.getmembers(module, inspect.isclass):
        if cls.__module__ == module_name:
            result[name] = {
                "signature": str(inspect.signature(cls)),
                "methods": {}
            }

            for method_name, method in inspect.getmembers(cls):
                if method_name in ["insert", "information", "save", "load"]:
                    if callable(method):
                        try:
                            result[name]["methods"][method_name] = {
                                "signature": str(inspect.signature(method)),
                                "source": inspect.getsource(method)
                            }
                        except Exception as e:
                            result[name]["methods"][method_name] = str(e)

    return result
