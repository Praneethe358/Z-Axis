import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import router as api_router

load_dotenv()

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("3d-converter-engine")

app = FastAPI(
    title="Z-Axis 3D Converter Engine",
    description="Headless microservice for generating 3D GLB meshes from 2D images",
    version="1.0.0"
)

# CORS Middleware Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix="/api/v1", tags=["3D Mesh Converter"])
app.include_router(api_router, tags=["Legacy / Direct"]) # Also maps /convert directly

@app.get("/health", summary="Health Check", tags=["Health"])
async def health_check():
    """Returns engine operational status and configuration state."""
    has_hf_token = bool(os.getenv("HF_API_TOKEN"))
    has_tripo_key = bool(os.getenv("TRIPO3D_API_KEY"))
    return {
        "status": "online",
        "engine": "Z-Axis 3D Converter Core",
        "version": "1.0.0",
        "providers": {
            "huggingface_configured": has_hf_token,
            "tripo3d_configured": has_tripo_key,
            "fallback_mode": not (has_hf_token or has_tripo_key)
        }
    }

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    logger.info(f"Starting Z-Axis 3D Converter Engine on http://{host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=True)
