"""键盘控制模块。

封装 Win32 虚拟键码按键模拟，
仅依赖 pywin32 与 config 模块。
"""

import time

import win32api
import win32con

import config


def press_key(key_name, delay=0.05):
    """按下并释放指定名称的按键。

    Args:
        key_name: 按键名称，须为 config.KEY_CODE 中的键（如 "W"、"SPACE"）。
        delay: 按下与释放之间的保持时长（秒），默认 0.05。

    Returns:
        bool: 按键是否已发送（键名不在键码表中时为 False）。
    """
    vk_code = config.KEY_CODE.get(key_name)
    if vk_code:
        win32api.keybd_event(vk_code, 0, 0, 0)
        time.sleep(delay)
        win32api.keybd_event(vk_code, 0, win32con.KEYEVENTF_KEYUP, 0)
        print(f"[触发] {key_name}")
        return True
    return False
