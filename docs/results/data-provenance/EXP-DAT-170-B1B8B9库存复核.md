---
title: EXP-DAT-170 B1B8B9库存复核
summary: 151个历史粗开隙候选密集复核后，B1、B8、B9分别保留9、35、28个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-170
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 151个历史开发粗开隙候选的密集波矢与空间分辨率复核
dataset_scope: B1、B8与B9历史开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-170_202611230300
---

# EXP-DAT-170 B1B8B9库存复核

历史粗频谱中为 B1、B8、B9 各选64个候选，近重复检查隔离41个；其余151个经 M9 密集波矢和分辨率复核，72个保持稳定开隙，已纳入[混合集v41并库审计](EXP-DAT-162-混合集v41审计.md)。[来源核验](../../../runs/20261123/EXP-DAT-170_202611230300/source_evidence.json) · [近重复检查](../../../runs/20261123/EXP-DAT-170_202611230300/near_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-170_202611230300/dense_comparison.json)

| 带对 | 筛重后候选 | 稳定开隙 | 可靠覆盖各自粗带隙中心 |
|---|---:|---:|---:|
| B1–B2 | 54 | 9 | 2 |
| B8–B9 | 51 | 35 | 21 |
| B9–B10 | 46 | 28 | 14 |

本批 B1 的粗中心0.30–0.34区间有36个候选，密集复核后均未保留稳定开隙；这是预选样本的结果，不能证明该频率不可行。各结构的粗中心不同，最后一列不表示同一个目标的命中率。候选按历史粗标签预选，不能将这些比例解释为随机结构或生成器命中率。[实验方案](../../../experiments/research/EXP-DAT-170-B1B8B9库存再补.md)
