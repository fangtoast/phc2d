---
title: EXP-DAT-132 B6多频独立场粗筛
summary: 四频独立周期场候选经密集复核确认68个B6稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-132
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 512个独立周期场引导后代81点MPB及115个粗开隙候选密集复核
dataset_scope: B6–B7四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-132_202611220920
---

# EXP-DAT-132 B6多频独立场粗筛

四组各128个独立母体的引导后代通过近重复筛查并完成81点 MPB，其中115个 B6–B7 粗开隙候选经密集复核，68个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-132_202611220920/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-132_202611220920/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 保持开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| 0.62 | 128 | 30 | 14 | 4 |
| 0.65 | 128 | 25 | 17 | 1 |
| 0.67 | 128 | 28 | 20 | 1 |
| 0.70 | 128 | 32 | 17 | 3 |

15个后代在阈值内与自身母体相近，按事先规则保留；没有需要隔离的其他匹配。未粗开隙者未密集复核，结果不代表生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-132_202611220920/child_near_summary.json) · [开发集合并审计](../../../runs/20261122/EXP-DAT-132_202611220920/overlay_validation.json)
