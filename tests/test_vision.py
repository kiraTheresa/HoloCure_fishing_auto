"""vision 模块单元测试：模板加载（含中文路径）与模板匹配精度。"""

import cv2
import numpy as np

import config
import vision


def test_load_templates_real():
    """从真实模板目录加载全部模板，且均为灰度图。"""
    templates = vision.load_templates()
    assert set(templates) == set(config.TEMPLATE_NAMES)
    for tpl in templates.values():
        assert tpl.ndim == 2


def test_load_templates_missing_dir(tmp_path):
    """目录不存在时应返回空字典而非抛异常。"""
    assert vision.load_templates(str(tmp_path)) == {}


def test_imread_unicode(tmp_path):
    """能够读取中文路径的图片文件，且内容一致。"""
    img = np.full((8, 10, 3), 128, dtype=np.uint8)
    path = tmp_path / "中文模板.png"
    ok, buf = cv2.imencode(".png", img)
    assert ok
    buf.tofile(str(path))

    loaded = vision.imread_unicode(str(path))
    assert loaded is not None
    assert np.array_equal(loaded, img)


def test_match_best_exact_location():
    """把模板粘贴到噪声背景的精确位置，匹配应返回精确坐标与高分。"""
    templates = vision.load_templates()
    name0 = "up_54_63"
    tpl = templates[name0]
    th, tw = tpl.shape

    rng = np.random.default_rng(42)
    roi = rng.integers(0, 255, size=(110, 110), dtype=np.uint8)
    roi[7:7 + th, 5:5 + tw] = tpl

    name, score, loc = vision.match_best(roi, {name0: tpl})
    assert name == name0
    assert score > 0.95
    assert loc == (5, 7)


def test_match_best_no_templates():
    """空模板表时应返回 (None, 0, None)。"""
    roi = np.zeros((110, 110), dtype=np.uint8)
    assert vision.match_best(roi, {}) == (None, 0, None)
