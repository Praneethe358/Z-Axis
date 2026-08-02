import os
import uuid
import shutil
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from services.bg_removal import remove_background
from services.mesh_generator import generate_3d_mesh

router = APIRouter()
logger = logging.getLogger(__name__)

STORAGE_INPUTS = os.path.abspath("storage/inputs")
STORAGE_OUTPUTS = os.path.abspath("storage/outputs")

os.makedirs(STORAGE_INPUTS, exist_ok=True)
os.makedirs(STORAGE_OUTPUTS, exist_ok=True)

@router.post("/generate-mesh", summary="Convert 2D Image to 3D GLB Mesh")
@router.post("/convert", summary="Convert 2D Image to 3D GLB Mesh (Alias)")
async def convert_image_to_3d_mesh(
    file: UploadFile = File(...),
):
    """
    Accepts an input image file, removes background, generates a 3D mesh (.glb),
    and streams the resulting file back to the caller.
    """
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400, 
            detail="Uploaded file must be a valid image (e.g. image/png, image/jpeg, image/webp)"
        )
    
    file_id = str(uuid.uuid4())
    original_ext = os.path.splitext(file.filename)[1] if file.filename else ".png"
    if not original_ext:
        original_ext = ".png"
        
    raw_filename = f"{file_id}_raw{original_ext}"
    input_path = os.path.join(STORAGE_INPUTS, raw_filename)
    
    try:
        # Step 1: Save uploaded raw image to temporary inputs directory
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        logger.info(f"Saved uploaded raw image to {input_path}")
        
        # Step 2: Strip background using bg_removal service
        clean_filename = f"{file_id}_clean.png"
        clean_path = os.path.join(STORAGE_INPUTS, clean_filename)
        remove_background(input_path, output_path=clean_path)
        
        # Step 3: Call AI mesh generator service to obtain .glb file
        output_filename = f"{file_id}.glb"
        glb_path = os.path.join(STORAGE_OUTPUTS, output_filename)
        generate_3d_mesh(clean_path, output_path=glb_path)
        
        if not os.path.exists(glb_path):
            raise HTTPException(status_code=500, detail="Generated GLB output file not found")
            
        # Step 4: Stream 3D asset back to client
        return FileResponse(
            path=glb_path,
            filename=f"mesh_{file_id[:8]}.glb",
            media_type="model/gltf-binary",
            headers={"Content-Disposition": f"attachment; filename=mesh_{file_id[:8]}.glb"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Processing failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Image to 3D conversion error: {str(e)}")
