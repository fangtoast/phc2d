---
title: EXP-INV-680 独立窗口全区检验
summary: 末轮窗口在两项比较中小幅改善平均带宽，三法均开隙 44 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-680
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口全区检验
dataset_scope: 672 的 120 组临界起点，七臂 192 FEM 各 1606 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-680_202612210544
---

# 独立窗口全区检验

窗口末轮组合相对五峰起点新开 8 组、丢失 0 组，开隙数从 36 到 44。全区细化后的起点计数与 675 的 427 点结果 38 组不同。119 组带宽改善，一组退步。

| 对照 | 末轮同掩膜 | 末轮胜 / 负 | 平均带宽增量与 97.5% 区间，百万分之一 |
|---|---|---|---|
| 十二点 | 107 | 11 / 2 | 6.34 [1.59, 12.31] |
| 等额首轮 | 109 | 9 / 2 | 4.63 [0.43, 9.86] |

两项预设比较通过。三法均开隙 44 组，各有 1 组相对起点退步。全换位也开隙 44 组，有 2 组退步。主要变化来自换位本身，末轮窗口的额外带宽收益较小。需由 681 复核。M9 分配 217.46 核时。

[逐组](../../../runs/20261221/EXP-INV-680_202612210544/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-680_202612210544/verified.sha256)

[方案](../../../experiments/research/EXP-INV-680-独立窗口全区检验.md) · [统计](../../../runs/20261221/EXP-INV-680_202612210544/metrics.json)
