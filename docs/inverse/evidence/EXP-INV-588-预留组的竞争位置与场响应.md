---
title: EXP-INV-588 预留组的竞争位置与场响应
summary: 预留组第一竞争点与原峰差值中位数 0.001259，五个起点已出现更高竞争点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-588
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 预留组的竞争位置与场响应
dataset_scope: 587 全部 75 个起点，补充 60 点和六处场计算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-588_202612202309
---

# 预留组的竞争位置与场响应

第一到第四竞争点落后原峰的频差中位数依次为 0.001259、0.004806、0.007782、0.009612。五个原样的第一竞争点已高于 587 原峰，其余三点没有超过原峰。场能量归一化最大偏差小于 2×10⁻¹³。

589 保留 587 的单峰基准，不针对这五个起点调整方法。比较时应区分原样遗漏和修改后的峰值反转。

[频差](../../../runs/20261220/EXP-INV-588_202612202309/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-588_202612202309/verified.sha256)

[方案](../../../experiments/research/EXP-INV-588-预留组的竞争位置与场响应.md) · [统计](../../../runs/20261220/EXP-INV-588_202612202309/metrics.json)
