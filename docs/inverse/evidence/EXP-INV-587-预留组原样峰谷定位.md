---
title: EXP-INV-587 预留组原样峰谷定位
summary: 预留组 75 个起点在加密采样下均为非正宽，四个高对称点漏掉 31 个更高的第三带峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-587
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 预留组原样峰谷定位
dataset_scope: 586 的 75 个预留起点，192 FEM 全区与四点对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-587_202612202306
---

# 预留组原样峰谷定位

75 个起点均在 365 点采样下保持非正宽。四个高对称点漏掉 31 个更高的第三带峰，没有超过 1e−7 的第四带漏谷。开发组对应为 39/97、0/97。预留组复现了第三带峰定位困难，尚不能说明设计收益。

全部起点交给 588 按原始规则选择竞争位置。为满足作业数上限，32 个逻辑分片由两个作业各分四轮执行，每轮每作业四片、每片 32 核。逐片核验索引、掩膜和加密位置。

[峰谷](../../../runs/20261220/EXP-INV-587_202612202306/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-587_202612202306/verified.sha256)

[方案](../../../experiments/research/EXP-INV-587-预留组原样峰谷定位.md) · [统计](../../../runs/20261220/EXP-INV-587_202612202306/metrics.json)
