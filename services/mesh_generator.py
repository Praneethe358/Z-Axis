import os
import time
import logging
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_3D_MODEL_URL = os.getenv(
    "HF_3D_MODEL_URL", 
    "https://api-inference.huggingface.co/models/ashawkey/tripo-sr"
)

TRIPO3D_API_KEY = os.getenv("TRIPO3D_API_KEY", "")
TRIPO3D_API_URL = os.getenv(
    "TRIPO3D_API_URL",
    "https://api.tripo3d.ai/v2/openapi/task"
)

def generate_mesh_hf(image_path: str, output_path: str) -> str:
    """
    Calls Hugging Face Inference API with clean image binary data
    and saves resulting GLB byte stream to output_path.
    """
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    
    with open(image_path, "rb") as img_file:
        image_bytes = img_file.read()
        
    logger.info(f"Sending image to Hugging Face Inference API ({HF_3D_MODEL_URL})...")
    response = requests.post(HF_3D_MODEL_URL, headers=headers, data=image_bytes, timeout=120)
    
    if response.status_code != 200:
        logger.error(f"HF API returned status {response.status_code}: {response.text}")
        raise RuntimeError(f"Hugging Face API failed [{response.status_code}]: {response.text}")
        
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(response.content)
        
    logger.info(f"Successfully downloaded GLB mesh from HF to {output_path}")
    return output_path


def generate_mesh_tripo3d(image_path: str, output_path: str) -> str:
    """
    Calls Tripo3D API to generate 3D mesh from image.
    """
    headers = {"Authorization": f"Bearer {TRIPO3D_API_KEY}"}
    
    # Step 1: Create task
    with open(image_path, "rb") as img_file:
        files = {"file": (os.path.basename(image_path), img_file, "image/png")}
        data = {"type": "image_to_3d"}
        res = requests.post(TRIPO3D_API_URL, headers=headers, files=files, data=data, timeout=60)
        
    if res.status_code != 200:
        raise RuntimeError(f"Tripo3D Task creation failed [{res.status_code}]: {res.text}")
        
    task_res = res.json()
    task_id = task_res.get("data", {}).get("task_id")
    if not task_id:
        raise RuntimeError(f"No task_id returned from Tripo3D: {task_res}")
        
    # Step 2: Poll task status
    poll_url = f"{TRIPO3D_API_URL}/{task_id}"
    for _ in range(30):
        time.sleep(3)
        poll_res = requests.get(poll_url, headers=headers, timeout=30).json()
        status = poll_res.get("data", {}).get("status")
        
        if status == "success":
            output_url = poll_res["data"]["output"]["model"]
            glb_data = requests.get(output_url, timeout=60).content
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(glb_data)
            return output_path
        elif status == "failed":
            raise RuntimeError(f"Tripo3D task failed: {poll_res}")
            
    raise TimeoutError("Tripo3D generation timed out after 90 seconds.")


def create_placeholder_glb(output_path: str) -> str:
    """
    Generates a minimal valid binary GLB file header for local testing/fallback
    when no external API key is provided.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    # Minimal GLB file header structure: magic (gTF=0x46546736), version 2, length, chunk header
    glb_header = bytearray([
        0x67, 0x54, 0x46, 0x32, # Magic: glTF
        0x02, 0x00, 0x00, 0x00, # Version: 2
        0x1C, 0x00, 0x00, 0x00, # Total length: 28 bytes
        0x00, 0x00, 0x00, 0x00, # Chunk length: 0
        0x4A, 0x53, 0x4F, 0x4E, # Chunk type: JSON
        0x7B, 0x7D, 0x20, 0x20  # Content: {}
    ])
    with open(output_path, "wb") as f:
        f.write(glb_header)
    logger.warning(f"No API key provided. Created fallback mock GLB at {output_path}")
    return output_path


def generate_3d_mesh(image_path: str, output_path: str = None) -> str:
    """
    Main entry point for generating 3D GLB mesh from clean PNG image.
    Routes to Hugging Face or Tripo3D based on environment config.
    """
    if not output_path:
        base, _ = os.path.splitext(image_path)
        output_path = f"{base}.glb"
        
    if HF_API_TOKEN:
        return generate_mesh_hf(image_path, output_path)
    elif TRIPO3D_API_KEY:
        return generate_mesh_tripo3d(image_path, output_path)
    else:
        logger.info("No HF_API_TOKEN or TRIPO3D_API_KEY detected in environment. Using fallback mode.")
        return create_placeholder_glb(output_path)
