---
title: EXP-INV-233 交换组合单次复算
summary: 复算前两名中两处改动更近的候选，纠正 3 组误选，比复算首名多纠正 1 组，优势未确立。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-233
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 交换组合单次复算
dataset_scope: 230 的 32 个开发母系，每组额外回放一个组合的四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-233_202612192057
---

# 交换组合单次复算

给定八次单侧响应，逐点合成后有 3 组未选中四点带宽最优解。额外复算一个候选时，直接查第一名纠正了 26 和 29。按最近距离在前两名中选择复算对象，还纠正了 16。两者在 16 组查询不同，最终只有一组收益。平均遗憾改善 0.0000203，97.5% 区间为 0 至 0.0000813，未通过优势判据。

按同点频移乘积选择的平均遗憾为 0.0000447，相对查首名一胜两负。在同一批数据发现相关性并回放决策，下一步固定策略换用未参与本轮组合的单侧动作。

[方案](../../../experiments/research/EXP-INV-233-交换组合单次复算.md) · [逐例](../../../runs/20261219/EXP-INV-233_202612192057/cases.csv) · [统计](../../../runs/20261219/EXP-INV-233_202612192057/metrics.json)
