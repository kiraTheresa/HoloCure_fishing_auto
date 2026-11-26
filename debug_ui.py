"""调试可视化模块。

封装 OpenCV 的绘制与调试窗口显示，
仅依赖 OpenCV，不涉及业务判定逻辑。
"""

import cv2


def annotate_match(zone_frame, name, score, loc, tpl_w, tpl_h):
    """在触发区域帧上绘制匹配框与标注文字（原地修改）。

    Args:
        zone_frame: 触发区域 BGR 帧。
        name: 命中的模板名。
        score: 匹配得分。
        loc: 匹配位置 (x, y)。
        tpl_w: 模板宽度。
        tpl_h: 模板高度。
    """
    cv2.rectangle(zone_frame, loc, (loc[0] + tpl_w, loc[1] + tpl_h), (0, 255, 0), 2)
    cv2.putText(zone_frame, f"{name.split('_')[0]} ({score:.2f})",
                (loc[0], loc[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)


def draw_fps(frame, fps):
    """在帧左上角绘制 FPS 文本。

    Args:
        frame: 全屏 BGR 帧（原地修改）。
        fps: 当前帧率。

    Returns:
        传入的帧（便于链式使用）。
    """
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    return frame


def draw_zone(frame, zone):
    """在帧上绘制触发区域边框。

    Args:
        frame: 全屏 BGR 帧（原地修改）。
        zone: 触发区域字典，含 x1/y1/x2/y2。

    Returns:
        传入的帧（便于链式使用）。
    """
    cv2.rectangle(frame, (zone["x1"], zone["y1"]), (zone["x2"], zone["y2"]), (255, 255, 0), 2)
    return frame


def show_windows(frame, zone_frame):
    """显示调试窗口并检测退出按键。

    Args:
        frame: 全屏 BGR 帧。
        zone_frame: 触发区域 BGR 帧。

    Returns:
        bool: 用户是否按下 q（True 表示请求退出）。
    """
    cv2.imshow("Trigger Zone", zone_frame)
    cv2.imshow("Full Screen", frame)
    return (cv2.waitKey(1) & 0xFF) == ord('q')
