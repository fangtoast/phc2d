---
title: EXP-INV-238 母系23偏移带边回查
summary: 终点两个偏移位置在第 13 步首次推翻四点命中，原胞的第三带已经有四点外竞争。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-238
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 母系23偏移带边回查
dataset_scope: 母系 23，目标 0.49，24 步完整搜索轨迹，终点 MPB 极值点回查 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-238_202612192120
---

# 母系23偏移带边回查

四点最早在第 13 步判断命中。加入终点全区求解确定的两个偏移波矢后，第 13 至 24 步均不覆盖目标。这里用终点反查历史，六点无法确定每一步的全区极值。

| 步数 | 四点目标裕量 | 六点目标裕量 | 第三带最高频率漏差 |
|---|---:|---:|---:|
| 0 | −0.080994 | −0.082390 | 0.001396 |
| 12 | −0.001305 | −0.004760 | 0.003579 |
| 13 | 0.000310 | −0.005308 | 0.005618 |
| 24 | 0.003182 | −0.001894 | 0.005076 |

第三带的竞争在原胞已存在，漏差单步增加最多在第 10 步。第 13 步增减各 4 个像素后，两种裕量首次异号。第四带在第 19 步首次出现超过 0.0005 的漏差。终点六点结论与 227 全区 MPB 一致。下一步分解第 13 步的八处改动。

[方案](../../../experiments/research/EXP-INV-238-母系23偏移带边回查.md) · [逐步](../../../runs/20261219/EXP-INV-238_202612192120/cases.csv) · [统计](../../../runs/20261219/EXP-INV-238_202612192120/metrics.json) · [核验](../../../runs/20261219/EXP-INV-238_202612192120/verification.log)
