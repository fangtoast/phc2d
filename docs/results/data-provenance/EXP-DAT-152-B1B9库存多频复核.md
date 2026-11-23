---
title: EXP-DAT-152 B1与B9库存多频复核
summary: 160个已有粗覆盖候选密集复核后，B1保留55个、B9保留68个稳定带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-152
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 160个按已有81点粗频谱选取的开发晶胞密集复核
dataset_scope: B1与B9多频开发侧库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-152_202611221240
---

# EXP-DAT-152 B1与B9库存多频复核

160个按粗带边预选的候选通过近重复检查；密集 MPB 复核后，B1–B2 的64个中55个、B9–B10 的96个中68个保持稳定正带隙。[密集结果](../../../runs/20261122/EXP-DAT-152_202611221240/dense_comparison.json) · [来源核验](../../../runs/20261122/EXP-DAT-152_202611221240/source_evidence.json)

| 带对 | 引导频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B1–B2 | 0.28 | 16 | 15 | 8 |
| B1–B2 | 0.30 | 16 | 16 | 14 |
| B1–B2 | 0.32 | 16 | 16 | 15 |
| B1–B2 | 0.34 | 16 | 8 | 7 |
| B9–B10 | 0.78 | 16 | 13 | 8 |
| B9–B10 | 0.82 | 16 | 11 | 8 |
| B9–B10 | 0.86 | 16 | 10 | 8 |
| B9–B10 | 0.90 | 16 | 11 | 7 |
| B9–B10 | 0.94 | 16 | 14 | 10 |
| B9–B10 | 0.96 | 16 | 9 | 9 |

候选按已有粗标签预选，比例不代表随机结构或生成器命中率；开发、验证、测试侧隔离和最终配额仍需合并审计。[实验方案](../../../experiments/research/EXP-DAT-152-B1B9库存多频续补.md)
