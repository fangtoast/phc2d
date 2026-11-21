---
title: EXP-DAT-039 参数孔形粗采样
summary: 四种参数孔形的128个名义晶胞在81点全BZ的开隙结果。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-039
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 128个硬掩膜在M9的81点全BZ MPB初筛
dataset_scope: DAT009四类参数孔形，各32个开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-039_202611212230
---

# EXP-DAT-039 参数孔形粗采样

DAT009 的128个名义晶胞中，仅11个在81点全BZ粗采样下存在 B7–B8 正带隙，其他八对均为0。指定 B2–B3 / 0.40、B3–B4 / 0.46、B5–B6 / 0.64、B7–B8 / 0.57 的粗采样命中均为0。四族各抽32个；11个B7粗开隙中10个是单圆、1个是椭圆加圆。[逐族统计](../../../runs/20261121/EXP-DAT-039_202611212230/coarse_coverage.json)

该结果是固定抽样参数、二值栅格和81点采样下的开发试点，不能推广为全部参数孔形无法开隙。11个B7候选均完成密集复核：全部变为伪带隙，其中4个未通过数值稳定性门槛，稳定正带隙与0.57可靠命中均为0。[密集复核](../../../runs/20261121/EXP-DAT-039_202611212230/refinement_results.json)四族几何包不含原始十带标签；此次实际求解的完整频谱和身份见[原始运行](../../../runs/20261121/EXP-DAT-039_202611212230/)。后续需要扩大参数范围或采用其他形貌族，同时对近目标晶胞探索变形。
