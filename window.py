"""窗口定位模块。

封装 Win32 窗口查找与客户区坐标计算，
仅依赖 pywin32，不涉及图像处理与按键操作。
"""

import win32gui


def find_window(title):
    """按窗口标题查找顶层窗口。

    Args:
        title: 窗口标题（精确匹配）。

    Returns:
        窗口句柄 int；未找到时返回 None。
    """
    hwnd = win32gui.FindWindow(None, title)
    return hwnd if hwnd != 0 else None


def get_client_rect(hwnd):
    """获取窗口客户区在屏幕上的位置与尺寸。

    Args:
        hwnd: 窗口句柄。

    Returns:
        tuple: (left, top, width, height)，客户区左上角的屏幕坐标与尺寸。
    """
    client_rect = win32gui.GetClientRect(hwnd)
    client_left_top = win32gui.ClientToScreen(hwnd, (0, 0))
    return client_left_top[0], client_left_top[1], client_rect[2], client_rect[3]
