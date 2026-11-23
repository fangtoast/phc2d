---
title: EXP-DAT-154 B5与B8跨带对库存复核
summary: 182个已有粗覆盖候选密集复核后，B5保留33个、B8保留112个稳定带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-154
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 182个按已有81点粗频谱选取的开发晶胞密集复核
dataset_scope: B5与B8多频开发侧库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-154_202611221300
---

# EXP-DAT-154 B5与B8跨带对库存复核

182个按粗带边预选的候选通过近重复检查；密集 MPB 复核后，B5–B6 的37个中33个、B8–B9 的145个中112个保持稳定正带隙。[密集结果](../../../runs/20261122/EXP-DAT-154_202611221300/dense_comparison.json) · [来源核验](../../../runs/20261122/EXP-DAT-154_202611221300/source_evidence.json)

| 带对 | 目标频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B5–B6 | 0.68 | 12 | 12 | 7 |
| B5–B6 | 0.70 | 9 | 7 | 1 |
| B5–B6 | 0.72 | 16 | 14 | 9 |
| B8–B9 | 0.72 | 12 | 10 | 7 |
| B8–B9 | 0.74 | 14 | 12 | 7 |
| B8–B9 | 0.76 | 16 | 11 | 9 |
| B8–B9 | 0.78 | 10 | 9 | 5 |
| B8–B9 | 0.80 | 16 | 9 | 6 |
| B8–B9 | 0.82 | 16 | 14 | 10 |
| B8–B9 | 0.84 | 16 | 14 | 9 |
| B8–B9 | 0.86 | 13 | 11 | 6 |
| B8–B9 | 0.88 | 16 | 12 | 7 |
| B8–B9 | 0.90 | 16 | 10 | 6 |

候选按已有粗标签预选，比例不代表随机结构或生成器命中率；开发、验证、测试侧隔离和最终配额仍需合并审计。[实验方案](../../../experiments/research/EXP-DAT-154-B5B8跨带对库存复核.md)
