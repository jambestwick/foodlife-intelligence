"""Optional image-quality screening; not food freshness or safety classification."""
from pathlib import Path

def inspect_image_quality(image_path):
    path=Path(image_path)
    if not path.is_file(): raise ValueError("image_path must be an existing file")
    try: import cv2
    except ImportError as exc: raise RuntimeError("Install vision extra: pip install 'foodlife-intelligence[vision]'") from exc
    image=cv2.imread(str(path))
    if image is None: raise ValueError("image could not be decoded")
    height,width=image.shape[:2]
    if width<1 or height<1: raise ValueError("image has invalid dimensions")
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    brightness=float(gray.mean())
    sharpness=float(cv2.Laplacian(gray,cv2.CV_64F).var())
    return {"filename":path.name,"width_px":int(width),"height_px":int(height),
            "mean_brightness":brightness,"laplacian_variance":sharpness,
            "review_flags":["low_brightness"] if brightness<30 else [],
            "interpretation":"image_quality_only_not_freshness_or_food_safety"}
