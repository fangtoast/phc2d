---
title: EXP-DAT-147 B1与B9跨带对库存复核
summary: 128个既有粗覆盖候选密集复核后，B1保留62个、B9保留50个稳定带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-147
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 128个按已有81点粗频谱选取的开发晶胞密集复核
dataset_scope: B1与B9多频开发侧库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-147_202611221150
---

# EXP-DAT-147 B1与B9跨带对库存复核

128个按粗带边预选的候选通过近重复检查；密集 MPB 复核后，B1–B2 的64个中62个、B9–B10 的64个中50个保持稳定正带隙。[密集结果](../../../runs/20261122/EXP-DAT-147_202611221150/dense_comparison.json) · [来源核验](../../../runs/20261122/EXP-DAT-147_202611221150/source_evidence.json)

| 带对 | 目标频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B1–B2 | 0.27 | 16 | 15 | 13 |
| B1–B2 | 0.29 | 16 | 16 | 16 |
| B1–B2 | 0.31 | 16 | 16 | 16 |
| B1–B2 | 0.33 | 16 | 15 | 15 |
| B9–B10 | 0.80 | 16 | 11 | 7 |
| B9–B10 | 0.84 | 16 | 14 | 7 |
| B9–B10 | 0.88 | 16 | 14 | 9 |
| B9–B10 | 0.92 | 16 | 11 | 5 |

原执行清单缺少逐掩膜 SHA-256；汇总前从原掩膜重新计算，并与来源掩膜身份及每个求解器身份记录逐一核对，形成保留原清单哈希的新核验清单。[B1核验清单](../../../runs/20261122/EXP-DAT-147_202611221150/verified_refine_inputs/b1/manifest.json) · [B9核验清单](../../../runs/20261122/EXP-DAT-147_202611221150/verified_refine_inputs/b9/manifest.json) 这些对象按已有粗标签预选，比例不代表随机结构或生成器命中率。[实验方案](../../../experiments/research/EXP-DAT-147-B1B9跨带对库存复核.md)
