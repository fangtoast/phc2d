---
title: EXP-DAT-142 B3空白频率粗筛
summary: 四频独立周期场候选经密集复核确认41个B3稳定开隙，其中有0.57和0.59目标命中。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-142
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 512个独立周期场引导后代81点MPB及116个粗开隙候选密集复核
dataset_scope: B3–B4四个频率区域的开发侧独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-142_202611221100
---

# EXP-DAT-142 B3空白频率粗筛

四组各128个独立母体的引导后代通过近重复筛查并完成81点 MPB，其中116个在 B3–B4 粗开隙，经密集复核41个保持开隙。[逐候选粗算](../../../runs/20261122/EXP-DAT-142_202611221100/coarse_summary.json) · [密集复核](../../../runs/20261122/EXP-DAT-142_202611221100/dense_comparison.json)

| 引导频率 | 候选 | 粗开隙 | 粗覆盖目标 | 保持开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 0.55 | 128 | 42 | 12 | 20 | 5 |
| 0.57 | 128 | 27 | 6 | 7 | 2 |
| 0.59 | 128 | 30 | 5 | 12 | 1 |
| 0.61 | 128 | 17 | 1 | 2 | 0 |

没有发现需要隔离的近重复。密集复核确认0.57和0.59各有目标命中，说明此前已知数据的频率空白中存在经过当前协议复核的结构；这些稀疏命中不代表整个区间覆盖充分，也不代表生成器筛选前命中率。未粗开隙者未密集复核。[实验方案](../../../experiments/research/EXP-DAT-142-B3空白频率探索.md)
