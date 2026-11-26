"""window 模块单元测试：通过 mock Win32 API 验证封装逻辑。"""

import win32gui

import window


def test_find_window_found(monkeypatch):
    monkeypatch.setattr(win32gui, "FindWindow", lambda cls, title: 12345)
    assert window.find_window("HoloCure") == 12345


def test_find_window_not_found(monkeypatch):
    monkeypatch.setattr(win32gui, "FindWindow", lambda cls, title: 0)
    assert window.find_window("HoloCure") is None


def test_get_client_rect(monkeypatch):
    """客户区原点的屏幕坐标 + 客户区宽高应正确组合。"""
    monkeypatch.setattr(win32gui, "GetClientRect", lambda hwnd: (0, 0, 800, 600))
    monkeypatch.setattr(win32gui, "ClientToScreen", lambda hwnd, pt: (100, 50))
    assert window.get_client_rect(12345) == (100, 50, 800, 600)
