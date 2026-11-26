# HoloCure Fishing Auto

[![CI](https://github.com/kiraTheresa/HoloCure_fishing_auto/actions/workflows/ci.yml/badge.svg)](https://github.com/kiraTheresa/HoloCure_fishing_auto/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

HoloCure 钓鱼 QTE 的桌面自动化脚本：屏幕采集 + OpenCV 模板匹配识别方向/圆圈符号，自动模拟按键完成钓鱼小游戏。由早期单文件脚本按单一职责原则重构为模块化工程结构，配套三层测试。

## 效果演示

<p align="center">
  <img src="docs/demo.gif" alt="自动钓鱼运行效果：触发区域内识别 QTE 符号并自动按键" width="720">
</p>

> 录制环境：1920 × 1080 无边框全屏。画面中可见 Trigger Zone 调试窗口的实时匹配框、命中模板名与得分，以及冷却限流后的自动按键触发。

*（`docs/demo.gif` 为演示素材占位，录制后放入即可。）*

## 工作原理

```mermaid
flowchart LR
    A[find_window\nWin32 窗口定位] --> B[mss 采集客户区帧]
    B --> C[裁剪 Trigger Zone ROI]
    C --> D[match_best\n模板匹配 阈值 0.7]
    D -->|命中| E[冷却限流判断]
    E --> F[press_key\nWin32 虚拟键码]
    D -->|超时无命中| G[双空格重置]
    B --> H[debug_ui\n双调试窗口可视化]
```

每轮 `FishingBot.step()` 完成一次「采集 → 匹配 → 触发 → 可视化」循环，主循环持续到按 `q` 退出。

## 设计取舍

| 决策 | 理由 |
|---|---|
| 依赖注入构造 `FishingBot` | `press_key`、屏幕采集器均可注入 mock，是三层测试（单元/集成/功能）能落地的前提 |
| `vision.py` 纯函数、零 I/O | 图像逻辑与窗口/按键隔离，模板匹配可独立做精度测试 |
| `imread_unicode` 中文路径兼容 | Windows 中文用户名下 OpenCV `imread` 会静默失败，绕过 `cv2.imdecode` 解决 |
| 冷却限流 | QTE 符号连续多帧命中，不加限流会连发按键；触发间隔由 `config` 统一管理 |
| 单向依赖、无环 | `config` 为唯一常量源，`main` 只做编排，重构后模块边界稳定 |

## 目录结构

```
├── main.py                 # 主程序入口：流程编排与主循环（FishingBot）
├── config.py               # 配置模块：模板、阈值、触发区域、按键映射
├── vision.py               # 视觉识别：模板加载（中文路径兼容）与模板匹配
├── window.py               # 窗口定位：Win32 窗口查找与客户区坐标计算
├── keyboard.py             # 键盘控制：Win32 虚拟键码按键模拟
├── debug_ui.py             # 调试可视化：匹配框标注与调试窗口
├── requirements.txt
├── templates/
│   └── 1920_1080/opaque/   # 模板图片（1920x1080 分辨率）
├── tests/                  # 单元 / 集成 / 功能测试（pytest）
└── docs/                   # 演示素材与设计备忘
```

## 使用方法

```bash
# 1. 安装依赖（Python 3.10+，Windows）
pip install -r requirements.txt

# 2. 启动 HoloCure 游戏后，在仓库根目录运行
python main.py

# 3. 运行中按 q 退出
```

运行前提：游戏分辨率为 1920x1080、窗口无边框全屏模式（触发区域坐标基于此校准）。若模板未加载或窗口未找到，脚本会打印原因并退出。

## 测试

```bash
python -m pytest tests/ -v
```

测试覆盖三个层级：

- **单元测试**：`test_config.py`（配置一致性）、`test_vision.py`（真实模板加载/中文路径/匹配精度）、`test_window.py`、`test_keyboard.py`、`test_debug_ui.py`（Win32 与 OpenCV 调用均通过 mock 验证）
- **集成测试**：`test_main.py` 中 `FishingBot` 的匹配触发、冷却限流、超时双空格等流程级逻辑
- **功能验证**：`test_main.py::test_main_functional` 以模拟屏幕采集器跑通 `main()` 完整链路（采集→匹配→按键→显示→退出）

CI（GitHub Actions, windows-latest）在每次推送时自动运行全部测试。

## 许可

[MIT](LICENSE)
