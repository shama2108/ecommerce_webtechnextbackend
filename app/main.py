from fastapi import FastAPI

app = FastAPI(
    title="Electronics Store API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Electronics Store API Running Successfully 🚀"
    }