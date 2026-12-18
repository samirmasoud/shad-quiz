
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

@app.get("/diagnostic")
def diagnostic():
    try:
        method = getattr(Shad, "send_quiz")
        return {
            "shad_class": "available",
            "send_quiz": "available",
            "signature": str(inspect.signature(method)),
            "documentation": inspect.getdoc(method)
        }
    except Exception as e:
        return {"error": str(e)}
