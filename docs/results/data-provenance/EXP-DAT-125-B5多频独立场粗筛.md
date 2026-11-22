---
title: EXP-DAT-125 B5多频独立场粗筛
summary: 四个固定频率引导的B5候选密集复核确认129个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-125
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个候选81点MPB及196个粗开隙候选密集复核
dataset_scope: 四频物理引导独立开发母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-125_202611220810
---

# EXP-DAT-125 B5多频独立场粗筛

四组各256个独立母体后代通过既定筛重并完成81点 MPB，196个 B5–B6 粗开隙候选经密集复核有129个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-125_202611220810/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-125_202611220810/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 保持开隙 | 可靠覆盖自身目标 |
|---|---:|---:|---:|---:|
| 0.62 | 256 | 66 | 46 | 1 |
| 0.64 | 256 | 40 | 26 | 7 |
| 0.66 | 256 | 44 | 27 | 7 |
| 0.68 | 256 | 46 | 30 | 2 |

74个后代在既定阈值内与自身母体相近，按预定规则保留；其他需要隔离的匹配为零。未粗开隙的候选未密集复核；结果不是生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-125_202611220810/child_near_summary.json) · [开发集合并审计](../../../runs/20261122/EXP-DAT-125_202611220810/overlay_validation.json)
