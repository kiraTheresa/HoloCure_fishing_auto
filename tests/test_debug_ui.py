"""debug_ui 模块单元测试：绘制函数与调试窗口行为。"""

import cv2
import numpy as np

import config
import debug_ui


def test_annotate_match_draws():
    zone = np.zeros((110, 110, 3), dtype=np.uint8)
    debug_ui.annotate_match(zone, "up_54_63", 0.95, (5, 7), 54, 63)
    assert zone.sum() > 0


def test_draw_fps_and_zone_return_frame():
    frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
    out = debug_ui.draw_zone(debug_ui.draw_fps(frame, 60.0), config.TRIGGER_ZONE)
    assert out is frame
    assert frame.sum() > 0


def test_show_windows_quit_on_q(monkeypatch):
    shown = []
    monkeypatch.setattr(cv2, "imshow", lambda title, img: shown.append(title))
    monkeypatch.setattr(cv2, "waitKey", lambda delay: ord("q"))

    frame = np.zeros((10, 10, 3), dtype=np.uint8)
    assert debug_ui.show_windows(frame, frame) is True
    assert shown == ["Trigger Zone", "Full Screen"]


def test_show_windows_continue(monkeypatch):
    monkeypatch.setattr(cv2, "imshow", lambda title, img: None)
    monkeypatch.setattr(cv2, "waitKey", lambda delay: -1)

    frame = np.zeros((10, 10, 3), dtype=np.uint8)
    assert debug_ui.show_windows(frame, frame) is False
