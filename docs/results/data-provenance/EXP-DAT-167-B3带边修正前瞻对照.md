---
title: EXP-DAT-167 B3带边修正前瞻对照
summary: 0.59密集复核后随机、原模型和修正模型均为同一个可靠命中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-167
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 三组各64次冻结查询、146个候选81点粗算及9个粗覆盖候选密集复核
dataset_scope: 独立周期场母体的B3物理引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-167_202611230010
---

# EXP-DAT-167 B3带边修正前瞻对照

在新的512个候选中，随机、原模型和上带边固定减0.01后的模型各选64个；三组去重后146个结构完成81点 MPB。对粗覆盖0.59的9个结构做 M9 密集波矢与分辨率复核，6个保留稳定开隙，只有1个可靠覆盖0.59。该结构同时被三组选中，因此每组可靠命中均为1/64，本池没有显示模型或修正带来优势。[冻结选样](../../../runs/20261123/EXP-DAT-167_202611230010/selection/selection.json) · [密集复核](../../../runs/20261123/EXP-DAT-167_202611230010/dense_comparison.json)

| 选择方法 | 查询数 | 粗覆盖0.59 | 密集复核可靠覆盖0.59 |
|---|---:|---:|---:|
| 随机 | 64 | 1 | 1 |
| 原模型 | 64 | 7 | 1 |
| 带边修正 | 64 | 6 | 1 |

两种模型选择各64个中有38个相同；三组的可靠命中是同一晶胞，不能相加。修正值取自历史诊断，在本独立候选池没有得到可靠命中改善。仅粗覆盖候选进入密集复核，可能遗漏粗阴性；单池结果也不能代表最终生成器筛选前命中率。[粗算](../../../runs/20261123/EXP-DAT-167_202611230010/coarse_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-167-B3带边修正前瞻对照.md)
