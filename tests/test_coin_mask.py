import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw


def test_coin_detection_excludes_unfiltered_light_canvas_border():
    path = Path(__file__).resolve().parents[1] / 'tasks/one-shot-apps/web-012-coin/checker.py'
    spec = importlib.util.spec_from_file_location('coin_grading', path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    background = Image.new('RGB', (160, 160), (238, 237, 229))
    assert checker._bbox(background) is None
    ImageDraw.Draw(background).ellipse((30, 20, 130, 140), fill=(140, 95, 40))
    x0, y0, x1, y1 = checker._bbox(background)
    assert 27 <= x0 <= 33 and 127 <= x1 <= 133
    assert 17 <= y0 <= 23 and 137 <= y1 <= 143
    mask = checker._coin_mask(background)
    assert mask.getpixel((80, 80)) and not mask.getpixel((31, 21))
