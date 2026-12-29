---
title: EXP-INV-235 双候选带边复算
summary: 四点预算分给前两名的预测带边后，64 组开发回放的误选从 8 组减至 3 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-235
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 双候选带边复算
dataset_scope: 234 同一批 32 个开发母系各两轮，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-235_202612192103
---

# 双候选带边复算

对排名前两位的编辑各查两个带边点，比把四点都用于第一名降低了平均遗憾。64 组中 5 胜、59 平。母系等权遗憾从 0.0000771 降至 0.0000625，改善量的 95% 区间为 0.0000031 至 0.0000301。这里比较的是测点数，实际求解两个结构的启动成本尚未测量。

不复算时有 14 组误选。把各自实算频率代入预测带边位置，原先选中的 14 个结构都能在这些位置恢复四点实际带宽。对这 14 对选中结构和最佳结构，预测位置上的频率误差对错排的贡献均大于漏掉更极端位置的贡献。若允许对所有候选读取预测位置的实算频率，仍有 2 组误选。此诊断使用了额外信息。

开发组已揭盲，下一步固定查询规则，在交叉重组的未算组合上检验。

[方案](../../../experiments/research/EXP-INV-235-双候选带边复算.md) · [逐例](../../../runs/20261219/EXP-INV-235_202612192103/cases.csv) · [统计](../../../runs/20261219/EXP-INV-235_202612192103/metrics.json)
