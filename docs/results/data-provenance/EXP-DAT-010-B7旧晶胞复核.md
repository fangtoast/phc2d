---
title: EXP-DAT-010 B7旧晶胞复核
summary: 24个B7–B8候选完成密采样复核，1个覆盖0.57。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-010
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: M9密采样24个硬掩膜，WSL固定带边点交叉计算
dataset_scope: 八类开发形貌、24个旧库候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-010_202611211500
---

# EXP-DAT-010 B7旧晶胞复核

24个旧库候选的硬掩膜均完成M9 MPB密采样。**22个通过带边数值门，其中1个在 B7–B8 覆盖0.57。** 该晶胞来自 DAT008 的 T02 多孔族，样本为 `pcsel_T02_1321`。密采样带边为 **0.56827074–0.57049721**，目标裕量约0.00049721。采样变化为0，r128→r160→r192 带边变化最大约0.00007361。另2个晶胞的数值门未通过。[逐结构汇总](../../../runs/20261121/EXP-DAT-010_202611211500/results.json)

对该样本，WSL Ubuntu 的 `meep_env` 在r128下重算两个已定位带边波矢，两个频率与M9结果的差均为0。此次交叉检查涵盖两个固定波矢，密采样全谱来自M9。[WSL固定点检查](../../../runs/20261121/EXP-DAT-010_202611211500/wsl_cross_check/results.json) · [M9晶胞频谱和数值门](../../../runs/20261121/EXP-DAT-010_202611211500/results/candidate_0003/refinement.json)

该结果确认一个已有二值晶胞在记录的有限网格和数值门下覆盖目标。24个候选经过开发选样，不能据此估计旧库自然命中率。下一步通过周边变形和其他母体扩展结构，同时统计带边稳定性与可覆盖频率。

后续 EXP-DAT-017 对4个近目标母体生成32个周期变形，其中13个在81点粗筛时覆盖0.57。这13个密集复核后均保留稳定正带隙，但 **0个可靠覆盖0.57**，带边收紧使全部目标覆盖消失。[复核结果](../../../runs/20261121/EXP-DAT-017_202611211650/refinement_results.json) 因此这13条可用于B7正带隙开发数据，不能作为0.57命中。

EXP-DAT-019 围绕成功母体及三个近目标母体提出32个不与前批周期等价的变形；24个粗筛覆盖0.57的候选均完成密集复核，全部保留稳定正带隙，其中 **10个可靠覆盖0.57，来自2个母体**。[续作复核](../../../runs/20261121/EXP-DAT-019_202611211715/refinement_results.json) 这些样本提高了开发集的目标覆盖，但母系集中，尚需更多独立母体。

EXP-DAT-026 从不同于首批的16个旧源记录中选样，密集复核得到5个稳定正带隙、**0个可靠覆盖0.57**。与现有开发集合并时，这5个中3个与已有晶胞周期等价，只新增2个结构；源记录不重复并不等于硬掩膜不同。[新源记录复核](../../../runs/20261121/EXP-DAT-026_202611211920/results.json)
