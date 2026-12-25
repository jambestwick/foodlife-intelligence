import sys,types
import pytest
from foodlife.vision import inspect_image_quality

def test_missing_image_rejected(tmp_path):
    with pytest.raises(ValueError): inspect_image_quality(tmp_path/"missing.jpg")

def test_image_quality_is_not_safety_claim(tmp_path,monkeypatch):
    p=tmp_path/"sample.jpg"; p.write_bytes(b"fixture")
    class Gray:
        mean_value=20
        def mean(self): return 20
    fake=types.SimpleNamespace(imread=lambda path:types.SimpleNamespace(shape=(10,20,3)),
        cvtColor=lambda img,code:Gray(),COLOR_BGR2GRAY=1,Laplacian=lambda gray,depth:types.SimpleNamespace(var=lambda:12.5),CV_64F=2)
    monkeypatch.setitem(sys.modules,"cv2",fake)
    result=inspect_image_quality(p)
    assert result["review_flags"]==["low_brightness"]
    assert "not_freshness_or_food_safety" in result["interpretation"]
