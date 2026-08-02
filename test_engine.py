"""
Phase 1 Verification Script: Test 3D Converter Engine locally.
Generates a sample image using PIL if none exists, sends it to the running FastAPI server or direct service layer,
and verifies receipt of a valid .glb file output.
"""

import os
import sys
from PIL import Image, ImageDraw

def create_sample_image(path: str = "storage/inputs/sample_test_cube.png"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = Image.new("RGB", (256, 256), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    # Draw a 3D-like box
    draw.rectangle([64, 64, 192, 192], fill=(41, 128, 185), outline=(24, 76, 110), width=4)
    img.save(path)
    print(f"Created synthetic test image: {path}")
    return path

def test_service_pipeline():
    print("=== Testing Service Direct Execution ===")
    sample_img = create_sample_image()
    
    from services.bg_removal import remove_background
    from services.mesh_generator import generate_3d_mesh
    
    nobg_path = "storage/inputs/sample_test_cube_nobg.png"
    clean_img = remove_background(sample_img, output_path=nobg_path)
    print(f"[1/2] Background removal succeeded: {clean_img}")
    
    out_glb = "storage/outputs/sample_test_cube.glb"
    mesh_path = generate_3d_mesh(clean_img, output_path=out_glb)
    print(f"[2/2] Mesh generation succeeded: {mesh_path}")
    
    assert os.path.exists(mesh_path), "GLB mesh file was not created!"
    assert os.path.getsize(mesh_path) > 0, "GLB mesh file is empty!"
    print("SUCCESS: Service pipeline verified!")

if __name__ == "__main__":
    test_service_pipeline()
