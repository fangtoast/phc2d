---
title: EXP-DAT-198 B4目标主动选样
summary: B4–B5的0.57目标中，主动组每64次查询确认3至4个，随机组确认1个。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-198
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立候选冻结选样、256个候选粗筛及32个候选密集复核
dataset_scope: B4–B5目标频率0.57的开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-198_202611231620
---

<!--
  B4 target-frequency prospective acquisition and physical replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-198 B4目标主动选样

在256个独立母体生成的 B4–B5 / 0.57 开发候选中，计算前冻结的主动模型组每64次查询确认 **3–4个**可靠目标覆盖，共享随机组确认 **1个**。全部候选完成81点十带 MPB 粗筛；全部16个目标粗覆盖候选及事先规定的16个最近粗阴性均完成密集复核。[冻结名单](../../../runs/20261123/EXP-DAT-198_202611231620/comparison/selection_frozen.json) · [完整对照](../../../runs/20261123/EXP-DAT-198_202611231620/comparison/dense_comparison.json)

| 方法 | 三个训练种子，各查询64个 | 81点粗覆盖 | 密集复核确认覆盖 |
|---|---|---|---|
| 旧模型 | 811、812、813 | 8、10、8 | 3、4、4 |
| 回灌新模型 | 811、812、813 | 9、9、9 | 4、4、3 |
| 共享随机组 | 固定随机名单 | 1 | 1 |

16个粗覆盖结构中15个保留稳定正带隙、9个可靠覆盖0.57；16个最近粗阴性中12个保留稳定正带隙、没有可靠覆盖0.57。确认覆盖使用按采样与分辨率误差收紧后的带边；未复核的粗阴性仍未知，因此表中确认数是下限。组间共享候选，不能按独立实验解读；本次发现模型选样在该候选池中的确认数高于随机组，未证明回灌新模型稳定优于旧模型。[逐结构复核](../../../runs/20261123/EXP-DAT-198_202611231620/dense_comparison.json) · [查询重叠](../../../runs/20261123/EXP-DAT-198_202611231620/comparison/query_overlap.json)

本批256个候选中16个在81点粗筛覆盖目标；若从该固定候选池均匀无放回抽64个，粗覆盖数的理论期望为4，本次冻结随机名单实际粗覆盖1个。该期望是基于已知整池粗标签的条件计算，不是新的随机实验，也不能与密集复核确认数直接比较。[随机基线诊断](../../../runs/20261123/EXP-DAT-199_202611231730/comparison/random_coarse_expectation.json)

单独以本批9个已确认目标结构为固定集合，均匀随机抽64个平均会抽到2.25个已确认结构，本次冻结随机名单抽到1个。其余224个未密集复核结构可能包含尚未确认的目标命中，因此该数是已确认集合的随机抽样期望，不是全部真实命中率。[密集确认集合的随机期望](../../../runs/20261123/EXP-DAT-198_202611231620/comparison/random_known_dense_expectation.json)

模型预测的是带边并据此排序，这是候选选样能力，不是生成器直接输出合格结构的命中率。有限阶 PWE 的6个目标预测与 MPB 粗筛16个目标覆盖没有交集，不能用其目标评分代替 MPB。[近似与粗筛比较](../../../runs/20261123/EXP-DAT-198_202611231620/proxy_vs_coarse.json)

27个保留稳定带隙的结构与现有9,639个晶胞及本批内部均无1%周期对称近重复，已连同物理谱作为开发数据加入扩充几何集，形成 **9,666个晶胞**：开发7,866、验证900、测试900。其中9个可靠覆盖0.57，9个里有5个被至少一组主动模型选中；27个来自本次全池复核，不能全部归为主动选样命中。扩充开发集中可靠覆盖 B4 / 0.57 的结构由187增至196。本次对照候选用于后续回灌后，下一轮评估须使用新的独立候选。[物理批次](../../../data/generated/exp_dat_198_b4_active_verified_v1/manifest.json) · [近重复检查](../../../runs/20261123/EXP-DAT-198_202611231620/active_additions_near/result.json) · [扩充身份](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_active27_v51/manifest.json) · [频率统计](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_active27_v51_frequency/summary.json) · [实验方案](../../../experiments/research/EXP-DAT-198-B4目标频率主动补样.md)
