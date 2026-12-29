---
title: EXP-INV-383 竞争临界点全区复核
summary: 12 个结构的第四带最低点都在 Γ。主例更新场后仍不及原样的目标裕量。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-383
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 竞争临界点全区复核
dataset_scope: 请求 8 的四组三法，12 个等面积结构，MPB 全区及五点合并
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-383_202612200802
---

# 竞争临界点全区复核

[382](EXP-INV-382-竞争临界点场更新.md) 中比较 M 与 Q 的第四带频差。全区采样发现，12 个结构的最低点均在 Γ，M 的落后量均超过 0.0005。加入原五点后结论相同。复核 382 原始三档分辨率的全部 36 组五点谱，最低点均为 Γ，第三带最高点均为 X。原评分只要求 Q 低于 M，这与 M 是否为全区最低点是两个问题。

## 新边界 48 对的主例

单位为归一化频率百万分之一。裕量由 X 的第三带频率决定。

| 方案 | M 高出 Γ | 目标裕量 | 采样与分辨率误差之和 |
|---|---:|---:|---:|
| 保留联合选址原样 | 871 | 329 | 179 |
| 冻结场替换 | 1069 | 192 | 190 |
| 更新场替换 | 1147 | 265 | 164 |

原样已使 M 失去最低位置，更新场进一步拉大差距却降低目标裕量。主例优势判据未通过。全批 12 个结构均通过数值门并名义覆盖 0.44，其中 11 个的两指标均超过误差和。新边界 64 对的冻结场方案裕量仅 0.000065，误差和 0.000121。

[390 复核选址](../../../experiments/research/EXP-INV-390-按实际竞争点选址.md) 将比较对象换为 Γ。M9 作业 8839960 使用 12 核 1425 秒。[逐项](../../../runs/20261220/EXP-INV-383_202612200802/design.csv) · [核验](../../../runs/20261220/EXP-INV-383_202612200802/design.sha256)

[方案](../../../experiments/research/EXP-INV-383-竞争临界点全区复核.md) · [统计](../../../runs/20261220/EXP-INV-383_202612200802/metrics.json)
