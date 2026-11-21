---
title: EXP-DAT-108 B5 剩余候选粗筛
summary: 对前瞻主动选样以外的 B5 候选完成粗筛并启动密集复核。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-108
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 348个候选的81点 MPB粗筛，74个粗开隙候选密集复核
dataset_scope: EXP-DAT-103未被选样的B5开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-108_202611220450
---

# EXP-DAT-108 B5 剩余候选粗筛

对 EXP-DAT-103 三组均未选中的348个候选执行81点 MPB，74个在 B5–B6 粗开隙；密集复核后44个稳定开隙。其中0.64引导组42个粗开隙候选中30个稳定开隙、6个可靠覆盖0.64；0.66引导组32个中14个稳定开隙、3个可靠覆盖0.66。[密集复核](../../../runs/20261122/EXP-DAT-108_202611220450/dense_comparison.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-108_202611220450/coarse_summary.json)

| 原物理引导频率 | 候选数 | 粗开隙 | 粗带隙覆盖该频率 |
|---|---:|---:|---:|
| 0.64 | 181 | 42 | 7 |
| 0.66 | 167 | 32 | 4 |

这批是物理引导候选中经主动选样和随机选样共同排除后的剩余池，结果受候选生成与选样影响，不代表整个结构空间的开隙比例。补样方案在原对照结果可见后制定，不是独立预注册比较；原对照的164个选中候选已经排除，不会因新增标签而更改。[实验方案](../../../experiments/research/EXP-DAT-108-B5未查询候选补样.md) · [原前瞻对照](EXP-DAT-103-B5独立候选粗筛.md)
