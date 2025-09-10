import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException, Body, Depends
from sqlalchemy.orm import Session

from .db import get_db
from .connectors.adobe_connector import run_report

def create_app() -> FastAPI:
    app = FastAPI(title="Marketing Hub API")

    # CORS for local dev (Vite default port)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/")
    async def root():
        return {"message": "Hello from FastAPI"}

    @app.post("/aa/report")
    async def aa_report(payload: dict = Body(...), db: Session = Depends(get_db)):
        try:
            result = run_report(payload, db=db)
            return result
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to run report: {exc}")

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run("apps.api.main:app", host="0.0.0.0", port=port, reload=True)
