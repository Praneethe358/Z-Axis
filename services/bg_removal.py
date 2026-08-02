import os
import logging
from PIL import Image
from rembg import remove

logger = logging.getLogger(__name__)

def remove_background(input_path: str, output_path: str = None) -> str:
    """
    Removes the background from an image file using rembg and saves as transparent PNG.
    
    Args:
        input_path (str): Path to original input image file.
        output_path (str, optional): Path where background-removed image should be saved.
                                     Defaults to input filename appended with '_nobg.png'.
                                     
    Returns:
        str: Path to the generated background-removed PNG file.
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input image not found at path: {input_path}")
        
    if output_path is None:
        base, _ = os.path.splitext(input_path)
        output_path = f"{base}_nobg.png"
        
    logger.info(f"Processing background removal for: {input_path}")
    
    try:
        with open(input_path, 'rb') as input_file:
            input_bytes = input_file.read()
            output_bytes = remove(input_bytes)
            
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'wb') as output_file:
            output_file.write(output_bytes)
            
        logger.info(f"Saved background-removed image to: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Error during background removal: {str(e)}")
        raise RuntimeError(f"Background removal failed: {str(e)}") from e
