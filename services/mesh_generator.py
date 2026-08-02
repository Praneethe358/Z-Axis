import os
import time
import shutil
import logging
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_SPACE_ID = os.getenv("HF_SPACE_ID", "stabilityai/TripoSR")

TRIPO3D_API_KEY = os.getenv("TRIPO3D_API_KEY", "")
TRIPO3D_API_URL = os.getenv(
    "TRIPO3D_API_URL",
    "https://api.tripo3d.ai/v2/openapi/task"
)


def generate_mesh_hf_space(image_path: str, output_path: str) -> str:
    """
    Uses Hugging Face Spaces Gradio API (100% free, no API key required)
    to generate 3D GLB mesh from a clean PNG image via the TripoSR Space.
    
    Flow:
      1. /preprocess — removes background & centers the object
      2. /generate   — runs TripoSR inference → returns .obj + .glb paths
    """
    from gradio_client import Client, handle_file
    import httpx
    
    max_retries = 3
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"[Attempt {attempt}/{max_retries}] Connecting to HF Space: {HF_SPACE_ID}...")
            client = Client(
                HF_SPACE_ID,
                token=HF_API_TOKEN or None,
                httpx_kwargs={"timeout": httpx.Timeout(60.0, connect=30.0)}
            )
            
            # Step 1: Preprocess image (background removal + centering)
            logger.info("Preprocessing image on HF Space...")
            processed_image = client.predict(
                handle_file(image_path),
                True,       # remove_background
                0.85,       # foreground_ratio
                api_name="/preprocess"
            )
            logger.info(f"Preprocessing complete: {processed_image}")
            
            # Step 2: Generate 3D mesh
            logger.info("Generating 3D mesh via TripoSR (this may take 15-30 seconds)...")
            obj_path, glb_path = client.predict(
                handle_file(processed_image),
                256,        # marching_cubes_resolution
                api_name="/generate"
            )
            logger.info(f"Generation complete! OBJ: {obj_path}, GLB: {glb_path}")
            
            # Step 3: Copy the GLB to our output path
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            shutil.copy2(glb_path, output_path)
            
            logger.info(f"Saved GLB mesh to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.warning(f"[Attempt {attempt}/{max_retries}] HF Space error: {e}")
            if attempt < max_retries:
                time.sleep(5)
                continue
            raise RuntimeError(f"HF Space generation failed after {max_retries} attempts: {e}")



import asyncio
from tripo3d import TripoClient, TaskStatus

def generate_mesh_tripo3d(image_path: str, output_path: str) -> str:
    """
    Calls Tripo3D API to generate 3D mesh from image using the official SDK.
    """
    async def _run_tripo():
        logger.info("Initializing Tripo3D Client...")
        async with TripoClient(api_key=TRIPO3D_API_KEY) as client:
            logger.info(f"Uploading image to Tripo3D: {image_path}")
            task_id = await client.image_to_model(image=image_path)
            logger.info(f"Task created successfully. Task ID: {task_id}. Polling for completion...")
            
            task = await client.wait_for_task(task_id)
            
            if task.status == TaskStatus.SUCCESS:
                logger.info("Tripo3D task completed! Downloading model...")
                temp_dir = os.path.dirname(output_path)
                downloaded_files = await client.download_task_models(task, temp_dir)
                
                model_file = downloaded_files.get("model")
                if model_file and os.path.exists(model_file):
                    shutil.move(model_file, output_path)
                    return output_path
                raise RuntimeError("Downloaded model file not found locally.")
            else:
                raise RuntimeError(f"Tripo3D task failed with status: {task.status}")

    return asyncio.run(_run_tripo())


import trimesh

def create_placeholder_glb(output_path: str) -> str:
    """
    Generates a fully valid 3D Box GLB mesh file for local testing/fallback
    when no external API key is provided.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # Create a 3D Box Mesh using trimesh
    mesh = trimesh.creation.box(extents=[1.0, 1.0, 1.0])
    mesh.export(output_path, file_type="glb")
    logger.warning(f"No API key provided. Created valid 3D fallback GLB mesh at {output_path}")
    return output_path


def generate_3d_mesh(image_path: str, output_path: str = None) -> str:
    """
    Main entry point for generating 3D GLB mesh from clean PNG image.
    Routes to HF Space (free), Tripo3D (paid), or fallback based on config.
    """
    if not output_path:
        base, _ = os.path.splitext(image_path)
        output_path = f"{base}.glb"
        
    if HF_API_TOKEN or HF_SPACE_ID:
        return generate_mesh_hf_space(image_path, output_path)
    elif TRIPO3D_API_KEY:
        return generate_mesh_tripo3d(image_path, output_path)
    else:
        logger.info("No API configuration detected. Using fallback mode.")
        return create_placeholder_glb(output_path)
