from fastapi import FastAPI

app = FastAPI()

try:
    from maxrubika import Shad
    library_status = "installed"
except Exception as e:
    library_status = str(e)

@app.get("/")
def home():
    return {
        "project": "Shad Quiz",
        "status": "running",
        "maxrubika": library_status
    }

@app.get("/health")
def health():
    return {"status": "ok"}
