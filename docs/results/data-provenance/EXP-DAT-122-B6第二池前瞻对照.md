---
title: EXP-DAT-122 B6第二池前瞻对照
summary: 同一固定模型在第二批独立候选上重复频率条件与随机对照。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-122
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次查询、并集164个粗算和23个目标粗覆盖候选密集复核
dataset_scope: 第二批512个独立母体和双频PWE引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-122_202611220740
---

# EXP-DAT-122 B6第二池前瞻对照

同一固定模型在第二批独立母体池中，两频率条件组各查询64个，目标粗覆盖候选密集复核后分别确认0.65有10个、0.67有3个可靠命中；共用随机组对应为1个和0个。[密集复核](../../../runs/20261122/EXP-DAT-122_202611220740/dense_comparison.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-122_202611220740/coarse_summary.json)

| 目标 | 条件组查询 | 条件组可靠命中 | 随机组查询 | 随机组可靠命中 |
|---|---:|---:|---:|---:|
| 0.65 | 64 | 10 | 64 | 1 |
| 0.67 | 64 | 3 | 64 | 0 |

第一池对应为2对0及3对0，两池都按本批标签产生前固定的名单查询。三组在第二池的并集为164个，23个目标粗覆盖候选密集复核后21个稳定开隙；其他候选未全部密集复核，因此上述为当前流程确认的命中数。此结果仅支持固定模型和两批物理引导候选上的试点判断，不证明其他几何分布、带对及连续频率均有效，也不是生成器筛选前命中率。[实验方案](../../../experiments/research/EXP-DAT-122-B6独立候选池复验.md) · [冻结选样](../../../runs/20261122/EXP-DAT-122_202611220740/selection/selection.json)
