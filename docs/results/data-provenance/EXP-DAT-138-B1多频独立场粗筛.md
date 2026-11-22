---
title: EXP-DAT-138 B1多频独立场粗筛
summary: 四频独立周期场候选经密集复核确认38个B1稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-138
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 504个独立周期场引导后代81点MPB及71个粗开隙候选密集复核
dataset_scope: B1–B2四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-138_202611221020
---

# EXP-DAT-138 B1多频独立场粗筛

512个独立母体各生成一个引导后代，8个后代因近重复被隔离，剩余504个完成81点 MPB 粗筛；其中71个在 B1–B2 粗开隙，经密集复核38个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-138_202611221020/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-138_202611221020/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖目标 | 保持开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 0.27 | 128 | 17 | 2 | 8 | 2 |
| 0.29 | 128 | 15 | 3 | 11 | 2 |
| 0.31 | 128 | 20 | 2 | 10 | 1 |
| 0.33 | 120 | 19 | 2 | 9 | 2 |

492个后代在阈值内与自身母体相近，按事先规则保留；其余匹配涉及其他候选并按规则隔离。未粗开隙者未密集复核，这些固定引导候选的命中率不代表生成器筛选前命中率。[后代筛查](../../../runs/20261122/EXP-DAT-138_202611221020/child_near_summary.json)
