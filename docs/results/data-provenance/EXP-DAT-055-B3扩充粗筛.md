---
title: EXP-DAT-055 B3 扩充粗筛
summary: 两个阶段频率各512个候选中，粗覆盖分别为120和114个。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-055
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 1024个开发候选的81点全BZ MPB
dataset_scope: 不同独立开发母体的物理引导二值后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-055_202611211920
---

# EXP-DAT-055 B3 扩充粗筛

在预先按目标分组、经过近重复筛查的1,024个引导二值候选中，81点 MPB 判断 B3–B4 分别有 **120/512** 个覆盖0.46、**114/512** 个覆盖0.49。[求解结果](../../../runs/20261121/EXP-DAT-055_202611211920/results.json) · [复核输入](../../../runs/20261121/EXP-DAT-055_202611211920/refine_inputs/manifest.json) 目标选样对照所选的17个不同粗命中优先密集复核，其余粗命中也纳入密集复核队列。

0.49 的114个粗覆盖候选中，107个保留稳定正带隙，83个可靠覆盖0.49；0.46 的120个粗覆盖候选中，109个保留稳定正带隙，74个可靠覆盖0.46。[0.49 密集复核](../../../runs/20261121/EXP-DAT-055_202611211920/f49_results.json) · [0.46 密集复核](../../../runs/20261121/EXP-DAT-055_202611211920/f46_results.json) 其中15个稳定结构此前已在主动选样对照入库，合并时按周期等价去重。

所有候选与冻结评估池及彼此按周期平移、D4 对称和40像素差筛查，未发现近匹配。[筛查](../../../runs/20261121/EXP-DAT-055_202611211920/near_summary.json) 粗覆盖不是稳定带隙的最终数量；这些结构由目标优化器直接产生，不能把该比例作为条件生成器筛选前命中率。
