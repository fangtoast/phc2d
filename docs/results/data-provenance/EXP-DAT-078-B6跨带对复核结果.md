---
title: EXP-DAT-078 B6 跨带对复核结果
summary: 对64个已有晶胞的 B6 带隙进行独立密集 MPB 复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-078
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 64个已有开发晶胞的 B6 密集 MPB
dataset_scope: 非 B6 主带对已验证晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-078_202611212330
---

# EXP-DAT-078 B6 跨带对复核结果

按已有频谱预选的64个晶胞，全部通过 B6–B7 数值稳定正带隙复核，其中17个可靠覆盖0.67。[逐晶胞复核](../../../runs/20261121/EXP-DAT-078_202611212330/refinement_results.json)

这些对象均为原开发集晶胞，因此增加的是64条 B6 认证标签，**不增加不同晶胞总数**。合并后的开发集有2854个不同晶胞，B6 认证数为262；其中72个可靠覆盖0.67，来自47条记录母系。每条标签保留 B6 独立求解的频谱、带边、误差和来源，合并已核验原始及当前快照的几何、母系和划分；另从真实数据中分配并整理九个带对的一个小样例，检查了 B6 次级认证频谱和连续条件采样。[全库检查](../../../runs/20261121/EXP-DAT-078_202611212330/overlay_validation.json) · [真实整理检查](../../../runs/20261121/EXP-DAT-078_202611212330/overlay_materialize_validation.json) 候选按先前采样带隙预选，64/64不是随机晶胞开隙率。
