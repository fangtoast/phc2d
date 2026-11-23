---
title: EXP-DAT-056 B7 物理引导粗筛
summary: 新独立母体的引导后代中有4个经密集复核可靠覆盖0.57。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-056
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 128个开发侧独立母体及其二值后代的81点MPB配对比较
dataset_scope: EXP-DAT-043独立周期场与B7目标引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-056_202611211930
---

# EXP-DAT-056 B7 物理引导粗筛

128个独立周期场母体中，81点 MPB 上有10个 B7–B8 粗开隙，**0个覆盖0.57**。固定 PWE 引导并二值化后，同母体的128个后代中有66个粗开隙，**10个粗覆盖0.57**。[配对结果](../../../runs/20261121/EXP-DAT-056_202611211930/paired_mpb.json)

后代与冻结评估池、新开发候选以及彼此按周期平移、D4 对称和40像素差阈值筛查，未发现近匹配。[筛查](../../../runs/20261121/EXP-DAT-056_202611211930/near_results.json) 这10个粗覆盖候选经密集波矢与分辨率复核后，7个保留稳定正带隙，4个在考虑数值误差后仍可靠覆盖0.57，来自4个不同随机场母体。[密集复核](../../../runs/20261121/EXP-DAT-056_202611211930/refinement_results.json) 引导优化器产生候选的比例不等同于生成器筛选前命中率。
