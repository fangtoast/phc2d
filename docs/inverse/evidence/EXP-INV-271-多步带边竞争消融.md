---
title: EXP-INV-271 多步带边竞争消融
summary: 固定带边排序的四点评分高于完整策略，移除交换和场差排序后分数下降，等待全区验证。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-271
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 多步带边竞争消融
dataset_scope: 245 同一 16 个母系，三种消融各 24 步
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-271_202612192316
---

# 多步带边竞争消融

固定排序只影响当步的候选比较。各法都重新计算选中结构的四点频率和电场，按实际四点结果从前缀中选择推荐。

| 策略 | 8 步覆盖 | 8 步均分 | 24 步覆盖 | 24 步均分 |
|---|---:|---:|---:|---:|
| 完整法 | 12 | 0.07828 | 15 | 0.14390 |
| 固定带边排序 | 11 | 0.07122 | 15 | 0.15593 |
| 去掉交换 | 12 | 0.07033 | 15 | 0.13144 |
| 去掉场差排序 | 12 | 0.05655 | 13 | 0.09598 |

完整法来自 [245](EXP-INV-245-预留母系多步覆盖.md)。三种消融的 48 条轨迹通过步数、边界、重复与推荐检查。四点 FEM 评分尚不能分辨遗漏极值的影响。24 步各推荐对应 48 个新结构，交由 [272](../../../experiments/research/EXP-INV-272-多步消融全区验证.md) 按冻结条件复核。M9 使用 16 核 110 秒。

[方案](../../../experiments/research/EXP-INV-271-多步带边竞争消融.md) · [推荐](../../../runs/20261219/EXP-INV-271_202612192316/choices.csv) · [核验](../../../runs/20261219/EXP-INV-271_202612192316/verification.log)
