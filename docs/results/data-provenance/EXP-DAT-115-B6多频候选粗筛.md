---
title: EXP-DAT-115 B6 多频候选粗筛
summary: 四个固定频率引导的独立 B6 开发候选粗筛。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-115
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个候选81点 MPB，237个粗开隙候选密集复核进行中
dataset_scope: 四频固定 PWE引导的独立开发母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-115_202611220600
---

# EXP-DAT-115 B6 多频候选粗筛

1,024个新独立母体后代通过既定近重复筛查并完成81点 MPB，237个在 B6–B7 粗开隙，正在密集复核。[逐候选粗算](../../../runs/20261122/EXP-DAT-115_202611220600/coarse_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-115_202611220600/child_near_summary.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖该频率 |
|---|---:|---:|---:|
| 0.63 | 256 | 60 | 8 |
| 0.65 | 256 | 61 | 11 |
| 0.67 | 256 | 56 | 3 |
| 0.69 | 256 | 60 | 9 |

44个后代与自身母体在1%像素阈值内接近，其中6个二值掩膜与母体完全相同；按预定规则保留。粗结果不代表密集开隙通过率或生成器命中率。[几何检查](../../../runs/20261122/EXP-DAT-115_202611220600/hard_change_diagnostics.json) · [实验方案](../../../experiments/research/EXP-DAT-115-B6独立母体多频补样.md)
