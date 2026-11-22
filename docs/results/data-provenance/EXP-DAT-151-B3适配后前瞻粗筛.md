---
title: EXP-DAT-151 B3适配后前瞻粗筛
summary: 0.57条件组粗命中9个、随机组5个，0.59条件组7个、随机组2个。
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
evidence_scope: MPB前冻结三组选样，各64次查询及167个不同候选81点粗算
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

任一目标粗覆盖的22个不同晶胞正在密集波矢及空间分辨率复核，粗覆盖尚不能当作可靠命中。模型由已有开发诊断选定，新池结果须保留单池及物理引导分布边界；它也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-151-B3适配后前瞻选样.md)
