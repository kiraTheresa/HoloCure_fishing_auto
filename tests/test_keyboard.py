"""keyboard 模块单元测试：通过 mock Win32 API 验证按键调用序列。"""

import win32con

import keyboard


def test_press_key_valid(monkeypatch, capsys):
    """有效按键应产生 按下 -> 释放 两次 keybd_event 调用并打印日志。"""
    calls = []
    monkeypatch.setattr(keyboard.win32api, "keybd_event",
                        lambda vk, scan, flags, extra: calls.append((vk, flags)))

    assert keyboard.press_key("W") is True
    assert calls == [(0x57, 0), (0x57, win32con.KEYEVENTF_KEYUP)]
    assert "[触发] W" in capsys.readouterr().out


def test_press_key_invalid(monkeypatch):
    """键码表外的按键不应产生任何调用，返回 False。"""
    calls = []
    monkeypatch.setattr(keyboard.win32api, "keybd_event",
                        lambda vk, scan, flags, extra: calls.append((vk, flags)))

    assert keyboard.press_key("F9") is False
    assert calls == []
