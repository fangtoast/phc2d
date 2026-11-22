---
title: EXP-DAT-144 B8多频独立场粗筛
summary: 四频独立周期场候选中148个B8粗开隙，经密集复核83个保持开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-144
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 512个引导后代81点MPB粗筛及148个粗开隙候选密集复核
dataset_scope: B8–B9四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-144_202611221120
---

# EXP-DAT-144 B8多频独立场粗筛

四组各128个独立母体的引导后代通过近重复筛查并完成81点 MPB，其中148个在 B8–B9 粗开隙；密集复核后83个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-144_202611221120/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-144_202611221120/dense_comparison.json) · [后代筛查](../../../runs/20261122/EXP-DAT-144_202611221120/child_near_summary.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖目标 | 保持开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 0.74 | 128 | 33 | 2 | 20 | 1 |
| 0.78 | 128 | 38 | 1 | 23 | 0 |
| 0.80 | 128 | 35 | 2 | 16 | 0 |
| 0.84 | 128 | 42 | 1 | 24 | 1 |

85个后代在阈值内与自身母体相近，按事先规则保留；没有需要隔离的其他匹配。候选经粗开隙预选，结果不代表生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-144-B8多频独立场补样.md)
