"""全局配置模块。

集中管理脚本的所有常量配置：模板目录、模板名称、匹配阈值、
触发区域坐标、模板-按键映射与虚拟键码表。

其他模块只允许从本模块读取配置，保证配置单一来源、无循环依赖。
"""

import os

# 模板图片目录（相对于本文件所在目录）
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates", "1920_1080", "opaque")

# 需要加载的模板名称（不含扩展名）
TEMPLATE_NAMES = ["up_54_63", "down_54_63", "left_60_57", "right_60_57", "circle_48_51"]

# 模板匹配判定阈值（TM_CCOEFF_NORMED 归一化相关系数）
MATCH_THRESHOLD = 0.7

# 钓鱼 QTE 符号触发区域（窗口客户区坐标系下的矩形）
TRIGGER_ZONE = {
    "x1": 1129,
    "y1": 709,
    "x2": 1225,
    "y2": 805
}

# 模板名称 -> 按键名称 的映射
TEMPLATE_TO_KEY = {
    "up_54_63": "W",
    "down_54_63": "S",
    "left_60_57": "A",
    "right_60_57": "D",
    "circle_48_51": "SPACE"
}

# 按键名称 -> Windows 虚拟键码 的映射
KEY_CODE = {
    "W": 0x57,
    "A": 0x41,
    "S": 0x53,
    "D": 0x44,
    "SPACE": 0x20
}
