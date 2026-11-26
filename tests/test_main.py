"""main 模块测试：FishingBot 集成逻辑（匹配触发/冷却/超时）与 main() 功能验证。"""

import time

import cv2
import numpy as np
import pytest

import debug_ui
import main as main_mod
import vision
import window as window_mod


@pytest.fixture(scope="module")
def templates():
    return vision.load_templates()


def make_fake_press():
    """构造记录调用历史的假按键函数。"""
    calls = []

    def fake_press(key_name, delay=0.05):
        calls.append(key_name)
        return True

    return fake_press, calls


def make_frame_with_template(templates, name="up_54_63"):
    """构造 1920x1080 噪声背景帧，并把指定模板粘贴进触发区域。"""
    rng = np.random.default_rng(42)
    frame = np.asarray(rng.integers(0, 255, size=(1080, 1920, 3)), dtype=np.uint8)

    tpl = templates[name]
    th, tw = tpl.shape
    x, y = config_x(), config_y()
    frame[y:y + th, x:x + tw] = cv2.cvtColor(tpl, cv2.COLOR_GRAY2BGR)
    return frame


def config_x():
    return main_mod.config.TRIGGER_ZONE["x1"] + 20


def config_y():
    return main_mod.config.TRIGGER_ZONE["y1"] + 20


# ---------- FishingBot 单元/集成逻辑 ----------

def test_handle_match_triggers_press_with_cooldown(templates):
    fake_press, calls = make_fake_press()
    bot = main_mod.FishingBot(templates, sct=None, hwnd=1, press_key=fake_press)
    zone = np.zeros((110, 110, 3), dtype=np.uint8)

    t0 = bot.last_detect_time + 10.0

    # 首次命中：触发对应按键
    assert bot.handle_match("up_54_63", 0.95, (5, 7), zone, t0) is True
    assert calls == ["W"]
    assert bot.last_press_time == t0

    # 冷却期内：不重复触发
    assert bot.handle_match("up_54_63", 0.95, (5, 7), zone, t0 + 0.05) is False
    assert calls == ["W"]

    # 冷却结束后：可再次触发（不同模板映射不同按键）
    assert bot.handle_match("down_54_63", 0.9, (5, 7), zone, t0 + 0.2) is True
    assert calls == ["W", "S"]

    # 命中会刷新检测时间
    assert bot.last_detect_time == t0 + 0.2


def test_handle_timeout_double_space(templates, monkeypatch):
    fake_press, calls = make_fake_press()
    monkeypatch.setattr(main_mod.time, "sleep", lambda s: None)

    bot = main_mod.FishingBot(templates, sct=None, hwnd=1, press_key=fake_press)
    t0 = bot.last_detect_time + 10.0

    bot.handle_timeout(t0)
    assert calls == ["SPACE", "SPACE"]
    assert bot.last_detect_time == t0


def test_step_triggers_key_and_exits(templates, monkeypatch):
    """集成：噪声帧中含 up 符号 → step 应触发 W 并请求退出。"""
    fake_press, calls = make_fake_press()
    bot = main_mod.FishingBot(templates, sct=None, hwnd=1, press_key=fake_press)
    bot.grab_frame = lambda: make_frame_with_template(templates)

    monkeypatch.setattr(debug_ui, "show_windows", lambda frame, zone: True)
    assert bot.step() is True
    assert calls == ["W"]


def test_step_timeout_triggers_double_space(templates, monkeypatch):
    """集成：无符号帧 + 检测计时超时 → step 应触发两次空格。"""
    fake_press, calls = make_fake_press()
    monkeypatch.setattr(main_mod.time, "sleep", lambda s: None)

    bot = main_mod.FishingBot(templates, sct=None, hwnd=1, press_key=fake_press)
    bot.grab_frame = lambda: np.asarray(
        np.random.default_rng(1).integers(0, 255, size=(1080, 1920, 3)), dtype=np.uint8)
    bot.last_detect_time = time.time() - bot.no_detect_timeout - 1

    monkeypatch.setattr(debug_ui, "show_windows", lambda frame, zone: True)
    bot.step()
    assert calls == ["SPACE", "SPACE"]


def test_run_loop_until_quit(templates, monkeypatch):
    """run() 应循环调用 step 直到其返回 True，随后销毁窗口。"""
    bot = main_mod.FishingBot(templates, sct=None, hwnd=1, press_key=lambda k: True)
    results = iter([False, False, True])
    monkeypatch.setattr(bot, "step", lambda: next(results))

    destroyed = []
    monkeypatch.setattr(main_mod.cv2, "destroyAllWindows", lambda: destroyed.append(1))

    bot.run()
    assert len(destroyed) == 1


# ---------- main() 功能验证 ----------

class FakeSct:
    """模拟 mss 采集器：grab 返回预置 BGRA 帧。"""

    def __init__(self, frame_bgra):
        self._frame = frame_bgra

    def grab(self, monitor):
        return self._frame

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_main_functional(monkeypatch, capsys, templates):
    """功能验证：模拟窗口与屏幕采集，跑通 main() 完整链路并触发按键。"""
    fake_press, calls = make_fake_press()

    frame_bgr = make_frame_with_template(templates)
    frame_bgra = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2BGRA)

    monkeypatch.setattr(window_mod, "find_window", lambda title: 4321)
    monkeypatch.setattr(window_mod, "get_client_rect", lambda hwnd: (0, 0, 1920, 1080))
    monkeypatch.setattr(main_mod.mss, "mss", lambda: FakeSct(frame_bgra))
    monkeypatch.setattr(main_mod.keyboard_mod, "press_key", fake_press)
    monkeypatch.setattr(debug_ui, "show_windows", lambda frame, zone: True)

    main_mod.main()

    out = capsys.readouterr().out
    assert "已加载模板" in out
    assert "已找到窗口" in out
    assert calls == ["W"]


def test_main_window_not_found(monkeypatch, capsys):
    """窗口不存在时应提前退出并打印提示。"""
    monkeypatch.setattr(window_mod, "find_window", lambda title: None)
    monkeypatch.setattr(debug_ui, "show_windows", lambda frame, zone: True)

    main_mod.main()
    assert "未找到" in capsys.readouterr().out
