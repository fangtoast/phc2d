---
title: EXP-INV-396 几何响应闭环调频
summary: 四点调频从原样一例提升至二十九例，几何校正未稳定胜过物理裕量。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-396
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 几何响应闭环调频
dataset_scope: B3–B4，22 个开发起点各配两个目标，四点有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-396_202612200910
---

# 几何响应闭环调频

四点有限元回放中，原样覆盖 1/44。八步内按目标裕量选择，纯物理、频谱校正、几何校正均覆盖 29/44，原覆盖策略为 28/44。按起点配对，几何校正相对原覆盖策略平均裕量增加 0.004839，98.33% 区间为 [0.002551, 0.007394]。相对纯物理和频谱校正分别增加 0.000308 和 0.000199，两个区间均跨零。学习增益未通过预定判据。

在此前所有候选第三带峰值均过高的 36 个请求中，三种裕量策略各恢复 21 个。纯物理策略剩余的 15 个失败请求均在第八步取到路径上最佳裕量，其中 14 个累计增加 512 个像素。可比较延长搜索与改变局部几何的效果，现有结果还无法确定失败原因。

从 176 条路径冻结 125 个不同的新终点，交由 [397](../../../experiments/research/EXP-INV-397-闭环调频全区验证.md) 全区核验。四点覆盖可能遗漏区内极值。

[逐例](../../../runs/20261220/EXP-INV-396_202612200910/choices.csv) · [核验](../../../runs/20261220/EXP-INV-396_202612200910/diagnostic.sha256)

[方案](../../../experiments/research/EXP-INV-396-几何响应闭环调频.md) · [统计](../../../runs/20261220/EXP-INV-396_202612200910/metrics.json)
