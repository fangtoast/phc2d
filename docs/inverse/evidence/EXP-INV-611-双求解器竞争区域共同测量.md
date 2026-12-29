---
title: EXP-INV-611 双求解器竞争区域共同测量
summary: 共同 203 点上，联合七步在 MPB 三档分辨率均正宽，同步 X 方案均为负宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-611
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双求解器竞争区域共同测量
dataset_scope: 269260 八个结构，统一竞争区域与对称点，MPB 128、160、192
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-611_202612210054
---

# 双求解器竞争区域共同测量

下表为同一批 203 个波矢的有符号宽度，单位为归一化频率百万分之一。

| 结构 | 128 | 160 | 192 |
|---|---:|---:|---:|
| 17 | −20 | 40 | −44 |
| 41 | 158 | 200 | 132 |
| 原 X 八步 | −350 | −265 | −372 |
| 原联合四步 | 171 | 145 | 207 |
| 全边界 X 七步 | −804 | −688 | −830 |
| 全边界 X 二十八步 | −4077 | −3983 | −4096 |
| 全边界联合一步 | 213 | 197 | 293 |
| 全边界联合七步 | 554 | 569 | 526 |

全边界联合七步最高第三带均在约 (−0.035,0.108)，第四带谷在 M。三档均优于该路径第一步、原联合四步和同步 X 路。旧单步 41 在 128 档补入内部峰后从 497 降至 158。原联合四步的第三带峰在低两档位于 X，在 192 档位于内部。上述结果使用事后统一的位置集，不能代替 610 的全区和保守阈值检查。

[逐档峰谷](../../../runs/20261221/EXP-INV-611_202612210054/shard_ledger.csv) · [核验](../../../runs/20261221/EXP-INV-611_202612210054/design.sha256)

[方案](../../../experiments/research/EXP-INV-611-双求解器竞争区域共同测量.md) · [统计](../../../runs/20261221/EXP-INV-611_202612210054/metrics.json)
