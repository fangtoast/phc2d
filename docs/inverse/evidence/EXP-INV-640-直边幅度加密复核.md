---
title: EXP-INV-640 直边幅度加密复核
summary: 256 网格再次支持全幅大于微扰，效应大小随网格变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-640
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 直边幅度加密复核
dataset_scope: 639 同一批 320 个位置，固定两处第三带波矢，256 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-640_202612210320
---

# 直边幅度加密复核

重新计算原始场后，320 个位置的法向占比高低顺序全部保持。按 639 统一正向口径，增料的五档均值为 −0.00024、−0.00116、0.01249、0.04315、0.08421，减料为 −0.00008、0.00183、0.01534、0.04252、0.07916。

全幅减 1% 的配对 97.5% 区间分别为 [0.07269,0.09636] 和 [0.06575,0.09419]。方向差增大的起点分别为 85/87 和 83/84。全幅逐位置方向差与 192 网格的平均绝对差为 0.00926。方向和幅度趋势可重复，数值尚未证明收敛。不能由此推断任意曲边、其他偏振或任意波矢均成立。

[直边逐位置](../../../runs/20261221/EXP-INV-640_202612210320/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-640_202612210320/verified.sha256)

[方案](../../../experiments/research/EXP-INV-640-直边幅度加密复核.md) · [统计](../../../runs/20261221/EXP-INV-640_202612210320/metrics.json)
