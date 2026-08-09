from PIL import Image

from voca_market.validation.image import inspect_jpeg


def test_valid_jpeg_is_fully_decoded(tmp_path):
    path = tmp_path / "画像.jpg"
    Image.new("RGB", (3, 2), "red").save(path, "JPEG")
    values, issues = inspect_jpeg(path)
    assert issues == []
    assert values["thumbnail_format"] == "JPEG"
    assert values["thumbnail_decode_status"] == "OK"


def test_renamed_png_is_rejected(tmp_path):
    path = tmp_path / "fake.jpg"
    Image.new("RGB", (2, 2)).save(path, "PNG")
    _, issues = inspect_jpeg(path)
    assert "INVALID_JPEG_FORMAT" in {code for code, _ in issues}


def test_non_image_is_a_recorded_problem(tmp_path):
    path = tmp_path / "bad.jpg"
    path.write_text("<html>not an image</html>")
    _, issues = inspect_jpeg(path)
    assert "JPEG_DECODE_FAILED" in {code for code, _ in issues}
