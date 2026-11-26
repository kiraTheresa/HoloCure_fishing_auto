"""视觉识别模块。

负责模板图片的加载（支持中文路径）与模板匹配，
仅依赖 OpenCV / NumPy 与 config 模块，不涉及窗口、按键等 I/O。
"""

import os

import cv2
import numpy as np

import config


def imread_unicode(path, flags=cv2.IMREAD_COLOR):
    """读取路径含中文/非 ASCII 字符的图片文件。

    OpenCV 原生 imread 在 Windows 下无法读取中文路径，
    因此使用 numpy 读入字节流后经 cv2.imdecode 解码。

    Args:
        path: 图片文件路径。
        flags: OpenCV 读取标志，默认彩色图。

    Returns:
        解码后的图像 ndarray；解码失败时返回 None。
    """
    data = np.fromfile(path, dtype=np.uint8)
    img = cv2.imdecode(data, flags)
    return img


def load_templates(template_dir=None, template_names=None):
    """从模板目录加载灰度模板图。

    Args:
        template_dir: 模板目录，默认使用 config.TEMPLATE_DIR。
        template_names: 模板名列表，默认使用 config.TEMPLATE_NAMES。

    Returns:
        dict: {模板名: 灰度图 ndarray}，仅包含成功加载的模板。
    """
    if template_dir is None:
        template_dir = config.TEMPLATE_DIR
    if template_names is None:
        template_names = config.TEMPLATE_NAMES

    templates = {}
    for name in template_names:
        path = os.path.join(template_dir, f"{name}.png")
        if os.path.exists(path):
            tpl = imread_unicode(path, cv2.IMREAD_GRAYSCALE)
            if tpl is not None:
                templates[name] = tpl
                print(f"已加载模板: {name}")
    return templates


def match_best(roi_gray, templates):
    """在 ROI 灰度图上匹配所有模板，返回得分最高者。

    Args:
        roi_gray: 待检索的灰度图像（触发区域裁剪帧）。
        templates: {模板名: 灰度图 ndarray} 字典。

    Returns:
        tuple: (最佳模板名, 最高匹配得分, 匹配位置 (x, y))。
               无模板可匹配时返回 (None, 0, None)。
    """
    best_score = 0
    best_name = None
    best_loc = None

    for name, tpl in templates.items():
        result = cv2.matchTemplate(roi_gray, tpl, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        if max_val > best_score:
            best_score = max_val
            best_name = name
            best_loc = max_loc

    return best_name, best_score, best_loc
