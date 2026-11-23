---
title: EXP-DAT-151 B3适配后前瞻粗筛
summary: 密集复核后0.57条件组命中3个、随机组2个，0.59条件组2个、随机组0个。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-151
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: MPB前冻结三组选样，167个候选81点粗算及22个目标粗覆盖候选密集复核
dataset_scope: 独立随机场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-151_202611221230
---

# EXP-DAT-151 B3适配后前瞻粗筛

改进训练的固定模型在新候选池粗筛中，0.57条件组确认9个粗覆盖、随机组5个；0.59条件组7个、随机组2个。两条件组及共享随机组各选64个，去重后实际查询167个不同晶胞，名单在本池 MPB 标签产生前冻结。[冻结选样](../../../runs/20261122/EXP-DAT-151_202611221230/selection/selection.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-151_202611221230/coarse_summary.json)

| 选样组 | 查询 | B3–B4 粗开隙 | 粗覆盖0.57 | 粗覆盖0.59 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 20 | 5 | 2 |
| 0.57条件 | 64 | 21 | 9 | 2 |
| 0.59条件 | 64 | 20 | 2 | 7 |

任一目标粗覆盖的22个不同晶胞经密集波矢及空间分辨率复核，16个保持开隙。0.57条件组确认3个可靠覆盖0.57，共用随机组确认2个；0.59条件组确认2个可靠覆盖0.59，随机组确认0个。粗筛未覆盖者没有全部密集复核，因此这些是当前筛选流程的已确认数量。[密集对照](../../../runs/20261122/EXP-DAT-151_202611221230/dense_comparison.json)

模型由已有开发诊断选定；两个目标的命中数量较少，新池结果须保留单池及物理引导分布边界，不能证明普遍优势或生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-151-B3适配后前瞻选样.md)
