---
title: EXP-INV-308 终点改动量与选址贡献
summary: 加入初始场位置后，两组全区带边误差均未稳定下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-308
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 终点改动量与选址贡献
dataset_scope: 292 等距 32 个与 288 固定目标 27 个完整起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-308_202612200205
---

# 终点改动量与选址贡献

比较允许交换与禁止交换路径的终点带边变化。按母系留一，用最终掩膜相对起点的增减面积拟合，等距组平均绝对误差从零预测的 0.0050183 降到 0.0020206。再加初始场位置对比为 0.0020791，差值的 97.5% 区间为 [−0.0000616, 0.0001970]。固定目标组依次为 0.0065104、0.0037592、0.0033323，后两者之差区间也跨零。

终点面积已包含搜索结果。下一步沿实际路径更新场，检查初始场是否过时。

[方案](../../../experiments/research/EXP-INV-308-终点改动量与选址贡献.md) · [汇总](../../../runs/20261220/EXP-INV-308_202612200205/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-308_202612200205/cases.csv)
