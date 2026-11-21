---
title: EXP-DAT-085 B6 第二池粗筛
summary: 第二个独立候选池上模型与随机选样的81点 MPB 粗算对照。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-085
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 第二个候选池上两组各64次查询的81点 MPB
dataset_scope: 256个新开发母体的 PWE 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-085_202611220100
---

# EXP-DAT-085 B6 第二池粗筛

固定模型与查询预算后，第二个新母体候选池上模型组64次查询有22个 B6–B7 粗开隙，随机组64次查询有16个；两组分别有1个粗覆盖0.67。两组重叠17个结构，查询并集111个均计算成功。[粗筛结果](../../../runs/20261122/EXP-DAT-085_202611220100/coarse_summary.json) · [固定选样](../../../runs/20261122/EXP-DAT-085_202611220100/selection/selection.json)

首池两组各有16个粗开隙，第二池模型组高出随机组6个；两个池仍不足以认定稳定优势。256个母体和其后代完成40像素周期对齐近重复筛查，后代11个与各自母体相近，未发现需隔离的匹配。[母体筛查](../../../runs/20261122/EXP-DAT-085_202611220100/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-085_202611220100/child_near_summary.json)

30个不同粗开隙候选已完成密集复核，去重后有22个稳定开隙、2个可靠覆盖0.67。模型组确认16个稳定开隙、1个可靠覆盖0.67；随机组确认12个稳定开隙、1个可靠覆盖0.67。无粗开隙的候选未做密集复核。[密集对照](../../../runs/20261122/EXP-DAT-085_202611220100/dense_comparison.json)

22个不同晶胞已并入开发集；合并后共有3457个不同晶胞，B6 认证数为368，其中86个可靠覆盖0.67。合并时核验此前全部329条次级带对频谱，并保留两组选样重叠身份。[合并检查](../../../runs/20261122/EXP-DAT-085_202611220100/overlay_validation.json)

第一池模型和随机组分别确认14、11个稳定开隙，第二池分别为16、12个；样本有限，不能据此确认模型稳定优于随机。模型训练目标是 B6 是否开隙，0.67覆盖只是附加观察，不证明模型学会指定频率。[首池对照](EXP-DAT-076-B6前瞻粗筛.md)
