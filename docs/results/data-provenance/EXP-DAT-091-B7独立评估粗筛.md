---
title: EXP-DAT-091 B7 独立评估粗筛
summary: 新冻结母系的 B7 / 0.57 验证和测试候选完成粗算。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-091
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 冻结划分后的1020个评估后代的81点 MPB
dataset_scope: 独立验证和测试母体的 B7 目标引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-091_202611220200
---

# EXP-DAT-091 B7 独立评估粗筛

物理求解前固定验证和测试各512个独立母体；全部母体通过近重复筛查，后代中4个因与参考或其他后代相近被隔离。剩余验证509个、测试511个完成81点 MPB。[母体筛查](../../../runs/20261122/EXP-DAT-091_202611220200/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-091_202611220200/child_near_summary.json)

| 划分 | 粗算结构 | B7粗开隙 | 粗覆盖0.57 | 稳定开隙 | 可靠覆盖0.57 |
|---|---:|---:|---:|---:|---:|
| 验证 | 509 | 261 | 34 | 26 | 19 |
| 测试 | 511 | 246 | 33 | 24 | 16 |

67个粗覆盖候选按预先固定规则全部完成密集复核；验证侧新增19个、测试侧新增16个可靠覆盖0.57的不同晶胞。两侧共50个稳定开隙晶胞在掩膜及规范化记录母系上互不重复，并与当前开发集无同键或同母系；先前40像素近重复筛查排除了其他匹配。[验证侧复核](../../../runs/20261122/EXP-DAT-091_202611220200/validation_refinement_results.json) · [测试侧复核](../../../runs/20261122/EXP-DAT-091_202611220200/test_refinement_results.json) · [划分检查](../../../runs/20261122/EXP-DAT-091_202611220200/evaluation_split_validation.json)

全部母体及后代均列入后续开发候选排除参考；本批是评估集建设，不是生成器成绩。当前样本仍不足以单独满足每带对验证100个、测试100个的正式配额。

纳入混合集后，均衡试点 v4 按九带对各开发80、验证10、测试10个不同晶胞整理；B7 / 0.57 的验证和测试各保留本批10个晶胞。实际 HDF5 和频谱、跨划分规范化母系、300次连续条件采样均已检查；开发侧40个 B7 / 0.57 预留晶胞仍来自40个既有1%近重复连通组。[试点检查](../../../runs/20261122/EXP-DAT-091_202611220200/pilot_v4_validation.json) · [分配](../../../runs/20261122/EXP-DAT-091_202611220200/mixed_v9_frequency_assignment.json)
