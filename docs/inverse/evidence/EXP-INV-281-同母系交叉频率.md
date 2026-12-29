---
title: EXP-INV-281 同母系交叉频率
summary: 交换目标频率后，24 步四点诊断完整法覆盖 16 组、禁交换覆盖 15 组，待全区检验。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-281
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同母系交叉频率
dataset_scope: 272 的 16 个起点，目标频率互换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-281_202612200005
---

# 同母系交叉频率

对 [272](EXP-INV-272-多步消融全区验证.md) 的同一批起点调换目标，偶数改为 0.49，奇数改为 0.44。两法各 16 条轨迹在第 8 步前缀均有 10 条四点覆盖。第 24 步前缀完整法 16 条覆盖，平均得分 0.13993，禁交换 15 条，平均得分 0.12556。

母系 38 两法均选中第 23 步相同掩膜。32 个推荐对应 31 个不同结构。M9 16 核运行 102 秒，WSL 核对初始结构、目标、动作和前缀通过。[282](../../../experiments/research/EXP-INV-282-交叉频率全区验证.md) 将对相同母系的四项全区结果作配对检验。四点评分不能证明交换收益受目标频率调节。

[方案](../../../experiments/research/EXP-INV-281-同母系交叉频率.md) · [推荐](../../../runs/20261220/EXP-INV-281_202612200005/choices.csv) · [核验](../../../runs/20261220/EXP-INV-281_202612200005/verification.log)
