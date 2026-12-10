from fastapi import FastAPI

app = FastAPI(title="GlowGuide API")


@app.get("/health")
def health_check():
    return {"status": "ok"}
