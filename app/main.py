from fastapi import FastAPI

from app.routers.assets import router as assets_router

app = FastAPI(
    title="Assets Tracker",
    description=(
        "Track and evaluate your assets across multiple sources: "
        "cash, gold, term deposits, fund certificates, and loans."
    ),
    version="0.1.0",
)

app.include_router(assets_router)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "message": "Assets Tracker is running"}
