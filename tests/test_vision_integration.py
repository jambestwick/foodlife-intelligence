import cv2
import numpy as np
from foodlife.vision import inspect_image_quality

def test_real_opencv_dark_and_bright_images(tmp_path):
    for level in (10,180):
        path=tmp_path/f"{level}.png"
        assert cv2.imwrite(str(path),np.full((32,48,3),level,dtype=np.uint8))
        result=inspect_image_quality(path)
        assert result["width_px"]==48
        assert result["height_px"]==32
        assert result["mean_brightness"]==level
        assert ("low_brightness" in result["review_flags"])==(level<30)
