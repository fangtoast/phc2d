---
title: EXP-INV-366 方向规律新起点
summary: 65536 个周期随机场中 54 个通过四点开隙初筛和近重复排查，前 32 个进入选址验证。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-366
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 方向规律新起点
dataset_scope: 独立随机场种子从 214000196608 连续取 65536 个
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-366_202612200702
---

# 方向规律新起点

## 新起点是否足够？

B3–B4 的 64 网格四点 FEM 初筛得到 54 个正带隙结构。与 42180 个参考掩膜和此前入选结构比较，平移及正方形对称变换后均未触发 2% 像素差排除条件。按原种子顺序锁定前 32 个用于 [367 选址](../../../experiments/research/EXP-INV-367-单项实算与方向修正.md)。四点筛选不保证全区开隙，后续若发现闭隙仍保留。

M9 作业 8839321 运行 151 秒，16 片各 8 核。WSL 核验全部频率顺序、掩膜身份、参考集摘要及前 32 个起点的排重结果。

[方案](../../../experiments/research/EXP-INV-366-方向规律新起点.md) · [统计](../../../runs/20261220/EXP-INV-366_202612200702/metrics.json) · [起点](../../../runs/20261220/EXP-INV-366_202612200702/ids.csv) · [核验](../../../runs/20261220/EXP-INV-366_202612200702/verified.sha256)
