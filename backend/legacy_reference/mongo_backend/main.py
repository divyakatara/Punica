from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.logs import router as logs_router
from routes.routine import router as routine_router

app = FastAPI(title="Skincare App API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(logs_router)
app.include_router(routine_router)


@app.get("/")
async def root():
    return {"message": "Skincare App API is running"}
