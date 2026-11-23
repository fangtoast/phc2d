---
title: EXP-DAT-043 独立周期场主动选样
summary: 分类器目标选样与随机选样在新周期场的首轮粗筛均未命中0.46。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-043
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 冻结模型与选样后对124个新场做81点全BZ MPB
dataset_scope: 2048个开发侧独立种子周期场，首轮两组各64次查询
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-043_202611212310
---

# EXP-DAT-043 独立周期场主动选样

用此前开发出的固定0.46分类器，在2,048个未标记独立种子周期场上先冻结目标选样与随机选样。两组各64次查询、实际重叠4个晶胞；124个唯一晶胞的81点 MPB 全部完成。两组在 B3–B4 / 0.46 粗筛均为 **0/64**。[冻结选样](../../../runs/20261121/EXP-DAT-043_202611212310/selection/selection.json) · [求解与分组结果](../../../runs/20261121/EXP-DAT-043_202611212310/results.json)

目标组有41个晶胞的集成分类分数至少0.5，但全部在81点采样下未覆盖0.46。分数经过正例加权训练且未校准；这说明该开发分类器在新场上的粗标签判断出现大量误报，不能将其解释为已验证的物理概率。81点粗负例未全部密集复核，不能据此断言目标在这些晶胞上严格不可实现。

同一候选池中剩余1,924个晶胞已经补算，2,048个均有81点十带频谱。B3–B4 粗开隙有12个，但覆盖0.46的为0个；覆盖0.49的有1个，未被首轮两组选中。[全池覆盖](../../../runs/20261121/EXP-DAT-043_202611212310/full_coverage.json) 此次0.46双组零命中与候选池本身在81点上没有目标覆盖一致。模型只针对0.46评分，不能据此评价其针对0.49的条件能力。这是一批独立种子、一个预先选定的开发模型和一次选样种子，尚不能代表所有几何族或最终生成器的筛选前命中率。
