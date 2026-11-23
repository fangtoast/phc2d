---
title: EXP-DAT-045 冻结候选近重复筛查
summary: 512个冻结候选在40像素阈值内无已知跨集合近匹配。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-045
evidence_level: data_acceptance
evidence_date: 2026-11-21
evidence_scope: 对齐周期平移及D4后的40像素阈值筛查
dataset_scope: 512个冻结验证及测试候选与已知开发参考
validation_backend: not_applicable
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-045_202611212330
---

# EXP-DAT-045 冻结候选近重复筛查

512个冻结验证与测试候选分别与55,391张既有参考掩膜及彼此比较；另与后来生成的2,048个开发场和288个物理引导变形补充比较。在64×64掩膜上，对所有周期平移、旋转与镜像取最小像素差，以最多40个不同像素作为预设近匹配阈值，**两次筛查均未发现阈值内匹配**。[基线筛查](../../../runs/20261121/EXP-DAT-045_202611212330/summary.json) · [新增开发场补查](../../../runs/20261121/EXP-DAT-045_202611212330/incremental_summary.json) · [物理引导变形补查](../../../runs/20261121/EXP-DAT-045_202611212330/pwe_near_summary.json) · [0.49变形补查](../../../runs/20261121/EXP-DAT-045_202611212330/pwe049_near_summary.json)

阈值内零匹配只证明本次参考范围与像素阈值下的结果；高于40像素的近似结构、参数族关联和未纳入参考集的样本不受这一筛查约束。候选仍需完成密集物理复核与均衡分配后，才能作为正式评估数据；本页没有使用测试频谱或模型表现来调整划分。
