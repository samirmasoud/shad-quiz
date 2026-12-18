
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
            result[module_name] = {
                "functions": [
                    name for name, obj in inspect.getmembers(module)
                    if inspect.isfunction(obj)
                ],
                "classes": [
                    name for name, obj in inspect.getmembers(module)
                    if inspect.isclass(obj)
                ]
            }
        except Exception as e:
            result[module_name] = str(e)

    return result
