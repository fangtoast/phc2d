---
title: EXP-INV-268 原锚误差与竞争抵消
summary: 34 的两项高估部分抵消，40 的竞争损失真实存在，统一缩小竞争项会误导选址。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-268
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 原锚误差与竞争抵消
dataset_scope: 243 的 229 个编辑，222 个可判
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-268_202612192309
---

# 原锚误差与竞争抵消

预测带宽减实算带宽等于原锚带宽误差减四点竞争损失误差，再加四点外的额外损失。两项都高估超过 0.0005 且相减后四点绝对误差缩小的有 37/222。新增、移除、混合分别为 23/106、8/55、6/61。按改动总面积不超过 64、65 至 256、超过 256 像素统计为 18/146、4/48、15/28。大面积编辑中更常见，不能排除候选来源和位置的影响。

| 母系与分侧缩放所选编辑 | 原锚带宽误差 | 竞争损失误差 | 四点外损失 | 实算带宽 |
|---|---:|---:|---:|---:|
| 34，增加 384 | 0.068167 | 0.054786 | 0 | 0.003430 |
| 40，增减各 64 | −0.009189 | 0.007429 | 0.002119 | −0.023996 |

表中误差按缩放前的一阶预测计算。34 的实际四点竞争损失为零，原本虚高的竞争损失抵消了部分原锚高估。40 的实算竞争损失为 0.070008，缩放后严重低估。原方法分别选择移除 64 和增减各 4 个像素。分侧缩放改变 8 次选择，仅 1 次改善，配对拟合改变 4 次，仅 1 次改善。后续直接学习选址评分和带边重选前的频移。

[方案](../../../experiments/research/EXP-INV-268-原锚误差与竞争抵消.md) · [分解](../../../runs/20261219/EXP-INV-268_202612192309/cases.csv) · [推荐](../../../runs/20261219/EXP-INV-268_202612192309/changes.csv) · [统计](../../../runs/20261219/EXP-INV-268_202612192309/metrics.json) · [核验](../../../runs/20261219/EXP-INV-268_202612192309/verification.log)
