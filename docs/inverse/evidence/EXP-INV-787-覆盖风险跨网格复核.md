---
title: EXP-INV-787 覆盖风险跨网格复核
summary: 十点与全区的覆盖判断全部一致，按方案匹配历史残差保住两个临界案例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-787
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 覆盖风险跨网格复核
dataset_scope: 384 个开发起点，每个七种候选，复用 779。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-787_202612211112
---

# 覆盖风险跨网格复核

2688 个候选中，十点与全区的严格覆盖判断无差异。七选一最多能覆盖 166 个起点，共享、方向、风险法分别达到 164、163、165 个。风险法相对方向多覆盖 2 个，无新增损失。112 改选后余量从 −0.00004843 到 0.00398219，505 保留原样从 −0.00001929 到 0.00138343。507 仍差 0.00001853，受下带边限制。

2304 个改后结构中，13 个第三带峰位落在原五峰之外，第四带未见相应变化。两网格不嵌套，788 检查合并极值后的选择。786 另作新噪声检验。

[逐例](../../../runs/20261221/EXP-INV-787_202612211112/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-787_202612211112/verified.sha256)

[方案](../../../experiments/research/EXP-INV-787-覆盖风险跨网格复核.md) · [统计](../../../runs/20261221/EXP-INV-787_202612211112/metrics.json)
