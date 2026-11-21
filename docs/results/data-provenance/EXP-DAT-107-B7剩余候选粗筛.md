---
title: EXP-DAT-107 B7 剩余候选粗筛
summary: 对前瞻主动选样以外的 B7 候选完成粗筛并启动密集复核。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-107
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 375个候选的81点 MPB粗筛，150个粗开隙候选密集复核
dataset_scope: EXP-DAT-105未被选样的B7开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-107_202611220440
---

# EXP-DAT-107 B7 剩余候选粗筛

对 EXP-DAT-105 三组均未选中的375个候选执行81点 MPB，150个在 B7–B8 粗开隙；密集复核后56个稳定开隙。其中0.56引导组62个粗开隙候选中12个稳定开隙、2个可靠覆盖0.56；0.57引导组88个中44个稳定开隙、7个可靠覆盖0.57。[密集复核](../../../runs/20261122/EXP-DAT-107_202611220440/dense_comparison.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-107_202611220440/coarse_summary.json)

| 原物理引导频率 | 候选数 | 粗开隙 | 粗带隙覆盖该频率 |
|---|---:|---:|---:|
| 0.56 | 185 | 62 | 3 |
| 0.57 | 190 | 88 | 13 |

这批是物理引导候选中经主动选样和随机选样共同排除后的剩余池，结果受候选生成与选样影响，不代表整个结构空间的开隙比例。EXP-DAT-105 的136个选中候选已在本批求解前排除，原对照的选样不会因新增标签而变更。[实验方案](../../../experiments/research/EXP-DAT-107-B7未查询候选补样.md) · [原前瞻对照](EXP-DAT-105-B7独立候选粗筛.md)
