---
title: EXP-DAT-148 B5与B6跨带对库存复核
summary: 58个已有粗覆盖候选密集复核后，B5保留12个、B6保留43个稳定带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-148
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 58个按已有81点粗频谱选取的开发晶胞密集复核
dataset_scope: B5与B6多频开发侧库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-148_202611221200
---

# EXP-DAT-148 B5与B6跨带对库存复核

58个按粗带边预选的候选通过近重复检查；密集 MPB 复核后，B5–B6 的13个中12个、B6–B7 的45个中43个保持稳定正带隙。[密集结果](../../../runs/20261122/EXP-DAT-148_202611221200/dense_comparison.json) · [来源核验](../../../runs/20261122/EXP-DAT-148_202611221200/source_evidence.json)

| 带对 | 目标频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B5–B6 | 0.62 | 1 | 1 | 1 |
| B5–B6 | 0.64 | 2 | 2 | 1 |
| B5–B6 | 0.66 | 10 | 9 | 3 |
| B6–B7 | 0.61 | 15 | 14 | 11 |
| B6–B7 | 0.63 | 16 | 16 | 16 |
| B6–B7 | 0.65 | 5 | 5 | 1 |
| B6–B7 | 0.67 | 9 | 8 | 6 |

原执行清单缺少逐掩膜 SHA-256；汇总前从原掩膜重新计算，并与来源掩膜身份及求解器身份记录逐一核对，形成保留原清单哈希的新核验清单。[B5核验清单](../../../runs/20261122/EXP-DAT-148_202611221200/verified_refine_inputs/b5/manifest.json) · [B6核验清单](../../../runs/20261122/EXP-DAT-148_202611221200/verified_refine_inputs/b6/manifest.json) 对象按已有粗标签预选，比例不代表随机结构或生成器命中率。[实验方案](../../../experiments/research/EXP-DAT-148-B5B6跨带对库存复核.md)
