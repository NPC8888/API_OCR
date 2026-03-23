from vietocr.tool.predictor import Predictor
from vietocr.tool.config import Cfg
import cv2
import numpy as np
from PIL import Image
import base64
import io

# Load VietOCR model ONCE globally
cfg = Cfg.load_config_from_name('vgg_transformer')
cfg['device'] = 'cpu'  # HF CPU first, cuda auto if avail
detector = Predictor(cfg)

def vietocr_read(image_path):
    """
    Read Vietnamese text using VietOCR
    """
    try:
        # Load image
        img_pil = Image.open(image_path).convert('RGB')
        
        # Predict
        text = detector.predict(img_pil)
        
        return text.strip()
    except Exception as e:
        print(f"VietOCR error: {e}")
        return ""

def image_to_base64(image_path):
    """
    Convert crop image to base64 for JSON response
    """
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    except Exception as e:
        print(f"Base64 encode error: {e}")
        return None

