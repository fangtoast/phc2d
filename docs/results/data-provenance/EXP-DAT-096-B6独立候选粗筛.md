---
title: EXP-DAT-096 B6 独立候选粗筛
summary: 在全新候选池对比固定带边预测器与随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-096
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集165个候选的81点 MPB及11个粗覆盖候选密集复核
dataset_scope: 512个新生成并筛重的 B6 开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-096_202611220250
---

# EXP-DAT-096 B6 独立候选粗筛

在新候选池上，经粗筛和密集复核，固定 ConvNeXt 的0.65条件组可靠覆盖5/64，随机组为0/64；0.67条件组和随机组均为0/64。不同频率上的表现并不一致。11个不同粗覆盖候选均稳定开隙；其余粗筛未覆盖候选未做密集复核。[密集复核](../../../runs/20261122/EXP-DAT-096_202611220250/dense_comparison.json) 下表为81点粗采样结果。[逐候选结果](../../../runs/20261122/EXP-DAT-096_202611220250/coarse_summary.json)

| 选样组 | 查询 | B6 粗开隙 | 粗覆盖 0.65 | 粗覆盖 0.67 |
|---|---:|---:|---:|---:|
| 0.65条件 | 64 | 24 | 7 | 2 |
| 0.67条件 | 64 | 24 | 2 | 0 |
| 随机 | 64 | 14 | 0 | 1 |

512个开发候选来自新种子生成的独立母体，按两个目标频率各256个进行固定 PWE 引导；母体及后代经近重复筛查后保留全部512个。沿用 EXP-DAT-092 的首个登记种子、第一轮模型集合，在任何本批 MPB 标签生成前固定选样；三组并集165个，两条件组重叠12个。[实验配置](../../../experiments/research/EXP-DAT-096-B6独立候选主动选样.md) · [固定选样](../../../runs/20261122/EXP-DAT-096_202611220250/selection/selection.json)

相较于先前受旧选样规则影响的剩余池，本次使用新候选；预测器仍是在观察过先前对照后选择，且样本来自固定 PWE 引导分布。结果体现该候选分布上的选样效果，不能代表生成器筛选前命中率或全部频率的表现。[前次对照](EXP-DAT-093-B6改进预测器前瞻粗筛.md)
