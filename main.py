"""主程序模块（入口）。

负责编排各模块：屏幕采集 → 触发区域裁剪 → 模板匹配 → 按键触发/超时处理 → 调试显示。
依赖 vision、window、keyboard、debug_ui、config，被所有模块单向依赖，无循环依赖。

运行方式（在 project 目录下）：
    python main.py
"""

import time

import cv2
import mss
import numpy as np

import config
import debug_ui
import keyboard as keyboard_mod
import vision
import window as window_mod


class FishingBot:
    """钓鱼 QTE 自动化主控制器。

    依赖通过构造函数注入（模板表、屏幕采集器、窗口句柄、按键函数），
    便于在测试中替换为模拟实现。
    """

    def __init__(self, templates, sct, hwnd,
                 press_key=None,
                 threshold=config.MATCH_THRESHOLD,
                 press_cooldown=0.15,
                 no_detect_timeout=5.0):
        """
        Args:
            templates: {模板名: 灰度图 ndarray} 字典。
            sct: mss 屏幕采集器实例（支持 .grab(monitor)）。
            hwnd: 目标窗口句柄。
            press_key: 按键函数，默认使用 keyboard.press_key。
            threshold: 模板匹配判定阈值。
            press_cooldown: 按键触发冷却时间（秒）。
            no_detect_timeout: 未检测到符号的超时时间（秒）。
        """
        self.templates = templates
        self.sct = sct
        self.hwnd = hwnd
        self.press_key = press_key if press_key is not None else keyboard_mod.press_key
        self.threshold = threshold
        self.press_cooldown = press_cooldown
        self.no_detect_timeout = no_detect_timeout

        self.last_press_time = 0.0
        self.last_detect_time = time.time()
        self.prev_time = time.time()

    def grab_frame(self):
        """抓取目标窗口客户区画面。

        Returns:
            ndarray: 全屏 BGR 帧。
        """
        left, top, width, height = window_mod.get_client_rect(self.hwnd)
        monitor = {"left": left, "top": top, "width": width, "height": height}
        img = np.array(self.sct.grab(monitor))
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    def handle_match(self, name, score, loc, zone_frame, curr_time):
        """命中模板时的处理：按冷却规则触发按键，更新检测时间并绘制标注。

        Args:
            name: 命中的模板名。
            score: 匹配得分。
            loc: 匹配位置 (x, y)。
            zone_frame: 触发区域 BGR 帧（用于绘制标注）。
            curr_time: 当前时间戳（秒）。

        Returns:
            bool: 本次是否触发了按键。
        """
        self.last_detect_time = curr_time
        triggered = False

        key_name = config.TEMPLATE_TO_KEY.get(name)
        if key_name and curr_time - self.last_press_time > self.press_cooldown:
            self.press_key(key_name)
            self.last_press_time = curr_time
            triggered = True

        tpl_h, tpl_w = self.templates[name].shape[:2]
        debug_ui.annotate_match(zone_frame, name, score, loc, tpl_w, tpl_h)
        return triggered

    def handle_timeout(self, curr_time):
        """超时处理：连续按两次空格并重置检测计时。"""
        print(f"[超时] {self.no_detect_timeout}秒未检测到符号，执行两次空格")
        self.press_key("SPACE")
        time.sleep(0.2)
        self.press_key("SPACE")
        self.last_detect_time = curr_time

    def step(self):
        """执行一轮完整流程：采集 → 匹配 → 触发/超时 → 调试显示。

        Returns:
            bool: True 表示用户按 q 请求退出。
        """
        frame = self.grab_frame()

        x1, y1 = config.TRIGGER_ZONE["x1"], config.TRIGGER_ZONE["y1"]
        x2, y2 = config.TRIGGER_ZONE["x2"], config.TRIGGER_ZONE["y2"]
        zone_frame = frame[y1:y2, x1:x2]
        zone_gray = cv2.cvtColor(zone_frame, cv2.COLOR_BGR2GRAY)

        name, score, loc = vision.match_best(zone_gray, self.templates)

        curr_time = time.time()
        if score >= self.threshold:
            self.handle_match(name, score, loc, zone_frame, curr_time)

        if curr_time - self.last_detect_time > self.no_detect_timeout:
            self.handle_timeout(curr_time)

        fps = 1 / (curr_time - self.prev_time)
        self.prev_time = curr_time

        frame = debug_ui.draw_fps(frame, fps)
        frame = debug_ui.draw_zone(frame, config.TRIGGER_ZONE)
        return debug_ui.show_windows(frame, zone_frame)

    def run(self):
        """主循环，直到用户按 q 退出后销毁所有窗口。"""
        while not self.step():
            pass
        cv2.destroyAllWindows()


def main():
    """程序入口：加载模板、定位窗口并启动机器人主循环。"""
    target_title = "HoloCure"

    x1, y1 = config.TRIGGER_ZONE["x1"], config.TRIGGER_ZONE["y1"]
    x2, y2 = config.TRIGGER_ZONE["x2"], config.TRIGGER_ZONE["y2"]
    print(f"触发区域: ({x1},{y1}) -> ({x2},{y2}), 尺寸: {x2 - x1}x{y2 - y1}")

    templates = vision.load_templates()
    if not templates:
        print("未加载到任何模板，退出")
        return

    hwnd = window_mod.find_window(target_title)
    if hwnd is None:
        print(f"窗口 '{target_title}' 未找到")
        return

    print(f"已找到窗口: {target_title}")
    print("钓鱼脚本已启动，按 q 退出")

    with mss.mss() as sct:
        bot = FishingBot(templates, sct, hwnd)
        bot.run()


if __name__ == "__main__":
    main()
