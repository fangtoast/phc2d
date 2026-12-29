---
title: EXP-INV-652 争议峰谷同点双求解
summary: 固定 MPB 分辨率仅补入共同峰谷，332145 和 402834 的修改由改善转为退步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-652
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 争议峰谷同点双求解
dataset_scope: 三项争议决定和四项对照，MPB 128、192、256 与 FEM 192、256 同点复查。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-652_202612210435
---

# 争议峰谷同点双求解

原有 MPB 128 两个带边在原位置复算差为零。保持求解器与分辨率不变，把起点和终点在两种求解器找到的峰谷合并，332145 和 402834 的增量随即变负。漏掉竞争位置足以解释两次翻转。336855 在所有对照下均为改善。

| 起点尾号 | MPB 原两点 | MPB 128 并集 | MPB 256 并集 | FEM 256 并集 |
|---|---:|---:|---:|---:|
| 332145 | +60 | −47 | −42 | −44 |
| 336855 | +281 | +370 | +288 | +217 |
| 402834 | +155 | −157 | −153 | −151 |
| 311359 | −1363 | −1204 | −1078 | −1053 |
| 345049 | −1124 | −1106 | −874 | −752 |
| 350347 | −252 | −266 | −92 | −6 |
| 441348 | −1462 | −1708 | −1663 | −1655 |

表中为修改后减修改前的有符号带宽，单位为归一化频率百万分之一。350347 的变化小于跨网格差，保留未决。其余六项满足本次方向稳定判据。653 继续加密这些位置。635 的原始独立判据不随事后补点改变。

[逐例](../../../runs/20261221/EXP-INV-652_202612210435/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-652_202612210435/verified.sha256)

[方案](../../../experiments/research/EXP-INV-652-争议峰谷同点双求解.md) · [统计](../../../runs/20261221/EXP-INV-652_202612210435/metrics.json)
