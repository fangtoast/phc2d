---
title: EXP-INV-393 全区与已知偏移点合并
summary: 已知偏移点在两个回填结构中低于原全区采样最低值，同点复算一致，目标覆盖不变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-393
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 全区与已知偏移点合并
dataset_scope: 378 的 62 条非随机记录，55 个不同结构，合并 338 和 340 的 128 分辨率 MPB 点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-393_202612200836
---

# 全区与已知偏移点合并

掩膜按摘要对应，重复位置两带频率的最大绝对差为 0.000000060。补回 Q = (0.01, −0.09) 后，以下两个结构的第四带最低值降低超过 0.00001。表内为 M 高于 Q 的归一化频差。

| 64 像素组 | 378 原采样的 M 落后量 | 合并后 128 | 192 同点复算 |
|---|---:|---:|---:|
| 只回填关键点 | 0 | 0.000138 | 0.000085 |
| 只回填邻位 (6, 11) | 0 | 0.000420 | 0.000422 |

两档分辨率下频差同号。M 在原采样中最低，但加入已知位置后已不再最低。两处残差均小于 0.0005。全部 62 条记录中，按 0.0005 判断 M 是否显著落后的结果和按 0.44 判断覆盖的结果均未改变。随机组缺少对应的额外测点，不据此更新原随机比较。

[逐例](../../../runs/20261220/EXP-INV-393_202612200836/details.csv) · [核验](../../../runs/20261220/EXP-INV-393_202612200836/verified.sha256)

[方案](../../../experiments/research/EXP-INV-393-全区与已知偏移点合并.md) · [统计](../../../runs/20261220/EXP-INV-393_202612200836/metrics.json)
