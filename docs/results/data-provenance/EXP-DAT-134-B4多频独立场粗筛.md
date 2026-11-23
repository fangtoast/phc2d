---
title: EXP-DAT-134 B4多频独立场粗筛
summary: 四频独立周期场候选经密集复核确认223个B4稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-134
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 512个独立周期场引导后代81点MPB及291个粗开隙候选密集复核
dataset_scope: B4–B5四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-134_202611220940
---

# EXP-DAT-134 B4多频独立场粗筛

四组各128个独立母体的引导后代通过近重复筛查并完成81点 MPB，其中291个在 B4–B5 粗开隙，密集复核后223个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-134_202611220940/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-134_202611220940/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖目标 | 密集复核后开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 0.53 | 128 | 74 | 10 | 57 | 9 |
| 0.57 | 128 | 66 | 18 | 56 | 15 |
| 0.61 | 128 | 75 | 11 | 59 | 7 |
| 0.65 | 128 | 76 | 9 | 51 | 3 |

108个后代在阈值内与自身母体相近，按事先规则保留；没有需要隔离的其他匹配。未粗开隙者未密集复核，结果不代表生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-134_202611220940/child_near_summary.json) · [开发集合并审计](../../../runs/20261122/EXP-DAT-134_202611220940/overlay_validation.json)
