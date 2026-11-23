---
title: EXP-DAT-141 B5多频独立场粗筛
summary: 四频独立周期场候选经密集复核确认65个B5稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-141
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 512个独立周期场引导后代81点MPB及98个粗开隙候选密集复核
dataset_scope: B5–B6四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-141_202611221050
---

# EXP-DAT-141 B5多频独立场粗筛

四组各128个独立母体的引导后代通过近重复筛查并完成81点 MPB，其中98个在 B5–B6 粗开隙，经密集复核65个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-141_202611221050/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-141_202611221050/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖目标 | 保持开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 0.60 | 128 | 26 | 0 | 12 | 0 |
| 0.62 | 128 | 23 | 2 | 18 | 2 |
| 0.64 | 128 | 23 | 6 | 17 | 4 |
| 0.66 | 128 | 26 | 6 | 18 | 4 |

22个后代在阈值内与自身母体相近，按事先规则保留；没有需要隔离的其他匹配。未粗开隙者未密集复核，不代表生成器筛选前命中率。[开发集合并审计](../../../runs/20261122/EXP-DAT-141_202611221050/overlay_validation.json)
