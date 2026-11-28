"""API SAHEL-ENERGY AI : prévision solaire + interface React compilée."""
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn

from app.api.routes import energy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "..", "static")
INDEX_HTML = os.path.join(STATIC_DIR, "index.html")

app = FastAPI(
    title="SAHEL-ENERGY AI",
    description="Prévision et analyse de la production solaire au Mali",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(energy.router, prefix="/api/energy", tags=["Énergie solaire"])


@app.get("/")
def root():
    if os.path.isfile(INDEX_HTML):
        return FileResponse(INDEX_HTML)
    return {
        "message": "Bienvenue sur SAHEL-ENERGY AI",
        "version": "1.0.0",
        "status": "online",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_files(full_path: str):
    """Sert le frontend compilé (API et interface sur le même port)."""
    if not os.path.isdir(STATIC_DIR):
        raise HTTPException(status_code=404, detail="Frontend non compilé")
    candidate = os.path.abspath(os.path.join(STATIC_DIR, full_path))
    if candidate.startswith(os.path.abspath(STATIC_DIR)) and os.path.isfile(candidate):
        return FileResponse(candidate)
    return FileResponse(INDEX_HTML)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
    )
