---
title: EXP-DAT-189 追加回灌前瞻粗筛
summary: 新候选池B7可靠命中新旧模型均高于随机，B9无已确认命中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-189
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立候选池冻结选样、512个候选粗筛和50个粗覆盖候选密集复核
dataset_scope: B7和B9独立开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-189_202611231500
---

<!--
  Prospective active selection after additional label feedback.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-189 追加回灌前瞻粗筛

新候选池针对 B7 / 0.59 与 B9 / 0.95 各生成256个开发结构。MPB计算前冻结旧模型、新模型各三个匹配种子及共享随机组，每组查询64个；全部512个候选已完成81点十带 MPB 粗筛。[冻结名单](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/selection_frozen.json) · [逐组对照](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/coarse_comparison.json)

| 目标 | 旧模型三种子粗覆盖 / 64 | 新模型三种子粗覆盖 / 64 | 随机粗覆盖 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 25、22、20 | 24、25、25 | 14 |
| B9 / 0.95 | 2、2、2 | 2、2、2 | 0 |

B7 两版模型均高于随机组，新模型相对旧模型的三个匹配种子分别少1个、多3个和多5个。B9 的两个粗覆盖结构均被六个模型组共同选中。全部50个各自目标粗覆盖候选已安排密集复核；粗覆盖不是可靠命中，不能将上表当作密集复核后的最终结果。[复核输入](../../../runs/20261123/EXP-DAT-189_202611231500/refine_inputs/manifest.json)

B9的两个粗覆盖候选已完成密集复核，均未保留稳定带隙，故六个模型组的已确认可靠命中均为0；共享随机组没有粗覆盖候选。粗阴性未全部密集复核，不能据此排除漏判。[B9阶段复核](../../../runs/20261123/EXP-DAT-189_202611231500/b9_dense_partial.json)

50个目标粗覆盖候选全部密集复核后，B7有44个保留稳定带隙，其中25个可靠覆盖0.59；B9两个均未保留稳定带隙。按冻结名单汇总各组已确认可靠目标命中：

| 目标 | 旧模型三种子 / 64 | 新模型三种子 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 18、15、13 | 15、16、16 | 7 |
| B9 / 0.95 | 0、0、0 | 0、0、0 | 0 |

B7两版均高于共享随机组；新模型相对旧模型分别少3个、多1个和多3个，未在所有种子下均改善。B9三种方法均无已确认命中。组间共享候选且粗阴性未全部密集复核，上表是已确认下限。[密集对照](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/dense_comparison.json) · [逐目标复核](../../../runs/20261123/EXP-DAT-189_202611231500/dense_comparison.json)

对冻结预测和全部512份已有81点频谱进行事后开隙排序诊断：在 B7 候选池中，B7 有146个粗开隙结构，追加回灌模型三个种子的 ROC AUC 为0.830、0.829、0.833；在 B9 候选池中，B9 有74个粗开隙结构，对应为0.577、0.568、0.569。B9 的开隙排序区分较弱，为进一步改进模型和查询策略提供了线索。这是粗采样上的开隙排序，既不是目标频率命中率，也不能推断其他候选分布或密集复核结果；部分带对的正例极少或为零。[九带对诊断](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/all_band_coarse_ranking_diagnostic.json)

EXP-DAT-190 从 B7 和 B9 的粗阴性查询并集中分别随机抽查32个，密集复核后分别有10个和1个结构保留稳定带隙，但均未可靠覆盖各自目标频率；因此上表的已确认命中数不变。抽样是在粗阳性结果已知后提出、求解前冻结，未抽查的粗阴性仍未知，且共享候选不能用于估计各选样组独立漏判率。[抽查统计](../../../runs/20261123/EXP-DAT-190_202611231600/dense_comparison.json) · [抽查方案](../../../experiments/research/EXP-DAT-190-追加回灌对照粗阴性抽查.md)

上述11个稳定开隙结构可作为后续开发候选：B7有10个、B9有1个。它们与 v49 候选库无完全相同掩膜或相同母系，并与1,800个冻结验证、测试结构及114个既有新增开发结构无1%周期对称近重复；当前尚未计入 v50 均衡实体。[近重复统计](../../../runs/20261123/EXP-DAT-190_202611231600/additions_near/summary.json) · [B7批次](../../../data/generated/exp_dat_190_b7_0_590_verified_v1/manifest.json) · [B9批次](../../../data/generated/exp_dat_190_b9_0_950_verified_v1/manifest.json)

从这11个结构中各抽取一个 B7 和 B9 晶胞，在 WSL `meep_env` 的 r128 下复算各自已定位的两个带边波矢，2/2与 M9 的带边差异不超过0.0005。这是固定波矢交叉检查，不能代替完整布里渊区重算。[固定带边检查](../../../runs/20261123/EXP-DAT-190_202611231600/additions_near/wsl_fixed_edges/results.json)

44个稳定 B7 晶胞与 v49 的1,800个验证、测试晶胞、另外70个新增开发晶胞之间及本批内部均无1%周期对称近重复；与 v49 候选库无完全相同掩膜或相同母系。[近重复](../../../runs/20261123/EXP-DAT-189_202611231500/additions_near/summary.json) · [身份检查](../../../runs/20261123/EXP-DAT-189_202611231500/additions_near/identity_summary.json)

抽取两个覆盖0.59的晶胞，在 WSL `meep_env` 的 r128 下复算已定位带边波矢，2/2与 M9 相差不超过0.0005；这是固定波矢交叉检查，不是完整布里渊区重算。该批次已用于 v50 开发侧扩充，均衡实体中的具体分配见 v50 审计。[固定带边检查](../../../runs/20261123/EXP-DAT-189_202611231500/additions_near/wsl_fixed_edges/results.json) · [v50审计](EXP-DAT-191-均衡集v50审计.md)

各组共用候选池且组间有重叠；这是候选选样对照，不是生成器筛选前命中率。粗阴性未全部密集复核，后续可靠命中统计为已确认下限。[实验方案](../../../experiments/research/EXP-DAT-189-追加回灌独立前瞻对照.md)
