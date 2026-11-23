---
title: EXP-DAT-199 B4回灌前瞻对照
summary: 等预算主动与随机回灌在B4目标频率试点中未显示稳定优势。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-199
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 冻结选样、256个候选粗筛及29个候选密集复核
dataset_scope: B4–B5目标频率0.57的开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-199_202611231730
---

<!--
  Prospective paired feedback comparison and physical replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-199 B4回灌前瞻对照

在 B4–B5 / 0.57 的单带对试点中，主动选样数据回灌后，未观察到相对同预算随机回灌的稳定优势。每组从同一独立候选池查询64个结构，三个配对种子的粗筛和密集复核结果如下。[冻结名单](../../../runs/20261123/EXP-DAT-199_202611231730/comparison/selection_frozen.json) · [密集复核对照](../../../runs/20261123/EXP-DAT-199_202611231730/comparison/dense_comparison.json)

| 查询模型或方法 | 81点粗筛覆盖0.57 | 密集复核确认覆盖0.57 |
|---|---|---|
| 未回灌模型，三个种子 | 7、8、7 | 2、3、2 |
| 主动回灌模型，三个种子 | 6、7、8 | 2、3、2 |
| 随机回灌模型，三个种子 | 8、7、8 | 3、2、2 |
| 共享随机查询名单 | 1 | 0 |

256个候选全部完成81点十带 MPB；13个粗筛目标覆盖结构中，12个在密集复核后保留稳定带隙，其中5个按不确定度收紧后的带隙可靠覆盖0.57。16个预先选定的最近粗阴性中，11个保留稳定带隙，没有可靠覆盖0.57。其余粗阴性未做密集复核，表中确认数因此是下限。[逐批统计](../../../runs/20261123/EXP-DAT-199_202611231730/dense_comparison.json)

每个回灌模型在相同初始数据上追加64个对应冻结查询的全部九带对81点标签，主动与随机回灌分别配对训练。主动与随机回灌的同种子名单各重合47、47、51个；各组不是独立样本。整池13个粗覆盖结构下，均匀无放回抽64个的事后理论粗覆盖期望为3.25，而唯一一次冻结随机名单为1；这不是新增随机实验。原训练损失对B3、B7、B9加权，B4参与损失但未单独加权。[重叠](../../../runs/20261123/EXP-DAT-199_202611231730/comparison/query_overlap.json) · [随机期望](../../../runs/20261123/EXP-DAT-199_202611231730/comparison/random_coarse_expectation.json) · [实验方案](../../../experiments/research/EXP-DAT-199-B4主动与随机回灌前瞻对照.md)

本结果检验预测模型对候选的选择与回灌，不是条件生成器筛选前的命中率。单池、单带对及有限随机对照尚不能支持九带对连续调频或最大相对带宽的最终能力结论。

23个稳定开隙晶胞与现有9,666个晶胞经1%周期对称近重复检查无匹配，已加入开发侧，形成 **9,689个晶胞**：开发7,889、验证900、测试900。新增的5个可靠覆盖0.57，使开发集该目标覆盖数由196增至201。23个来自整池物理复核，其中12个被至少一组主动回灌模型选中；5个目标结构中有3个被至少一组主动回灌模型选中，不能将整批新增归因于主动选样。[去重](../../../runs/20261123/EXP-DAT-199_202611231730/active_additions_near/result.json) · [扩充身份](../../../runs/20261123/EXP-DAT-199_202611231730/training_geometry_dat199_v51/manifest.json) · [频率统计](../../../runs/20261123/EXP-DAT-199_202611231730/training_geometry_dat199_v51_frequency/summary.json)

包含认证结构、掩膜、频率统计及近重复证据的归档已存于 M9 与 N56 的 `runs/20261123/EXP-DAT-199_202611231730/dat199_verified_delivery.tar.gz`，两端 SHA-256 均为 `fdda657c90908019b41aec91e429591430738f0d0fdec5a995a6601e81674059`。
