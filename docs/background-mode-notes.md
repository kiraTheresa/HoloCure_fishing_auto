
## 后台挂机方案讨论


第 0 步：3 个探针实验（后台模拟继续？PostMessage 有效？手柄可用？）
   ├─ PostMessage 有效 → PrintWindow 采集 + PostMessage 输入（零新依赖，最简）
   ├─ PostMessage 无效但手柄可用 → PrintWindow/WGC 采集 + ViGEm 虚拟手柄（最稳）
   └─ PrintWindow 黑帧 → 换 WGC（windows-capture）
兜底：游戏若失焦即暂停 → 只能虚拟机方案或放弃后台
