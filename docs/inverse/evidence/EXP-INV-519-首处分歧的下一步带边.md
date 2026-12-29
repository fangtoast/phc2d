---
title: EXP-INV-519 首处分歧的下一步带边
summary: 对角去料单项可复现首处分歧的两批子组中，下一步十三点谷值和带宽均提高。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-519
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 首处分歧的下一步带边
dataset_scope: 494 与 511 的前四步首次分歧，原场十三点 FEM 及五步终点复查
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-519_202612201812
---

# 首处分歧的下一步带边

第一批 52 个分歧排除第五步 4 个、多项或不明确 8 个，第二批 83 个排除多项或不明确 15 个。仅对角去料一项满足单独复现且移除改变选择的有 18 和 33 例。开启交互相对关闭，在分歧动作之后，十三点带宽分别有 16 和 27 例增加。

以下单位为归一化频率的百万分之一。两批第四带谷平均升高 91.4 和 82.3，配对 98.75% 区间为 [39.8, 145.6] 和 [40.9, 125.9]。第三带峰平均升高 19.2 和 8.1。净增宽 72.2 和 74.2，区间为 [39.6, 103.9] 和 [36.3, 126.2]，达到所选子组预设判据。

五步后的 287 点平均增宽分别为 269.7 和 313.1，期间仍有其他修改。其他类别中，78995 和 59410 在首次分歧后十三点带宽均减小，五步终点则增宽。时间和采样共同变化，不能只归因于后续编辑。下一步在 520 直接复核对角去料组首次分歧后的 102 个结构，排除十三点遗漏。

[逐例](../../../runs/20261220/EXP-INV-519_202612201812/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-519_202612201812/verified.sha256)

[方案](../../../experiments/research/EXP-INV-519-首处分歧的下一步带边.md) · [统计](../../../runs/20261220/EXP-INV-519_202612201812/metrics.json)
