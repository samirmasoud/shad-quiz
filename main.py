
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
    import maxrubika
    import pkgutil

    return {
        "package_file": maxrubika.__file__,
        "modules": [
            item.name
            for item in pkgutil.walk_packages(
                maxrubika.__path__,
                maxrubika.__name__ + "."
            )
        ]
    }
