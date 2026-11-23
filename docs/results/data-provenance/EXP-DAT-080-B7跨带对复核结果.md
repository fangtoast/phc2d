---
title: EXP-DAT-080 B7 跨带对复核结果
summary: 对64个已有晶胞的 B7 带隙进行独立密集 MPB 复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-080
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 64个已有开发晶胞的 B7 密集 MPB
dataset_scope: 非 B7 主带对已验证晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-080_202611220010
---

# EXP-DAT-080 B7 跨带对复核结果

按已有频谱预选的64个晶胞中，63个通过 B7–B8 稳定正带隙复核，来自63条记录母系；其中5个可靠覆盖参考频率0.72，没有新增覆盖0.57的结构。[逐晶胞复核](../../../runs/20261122/EXP-DAT-080_202611220010/refinement_results.json)

这些晶胞均已存在于开发集，增加的是63条独立 B7 认证，不是63个新晶胞。合并后仍为2854个不同晶胞，B7 认证数从211增至274，可靠覆盖0.57的结构仍为83个。真实 HDF5 检查核验了全部127条次级带对频谱、几何和谱系，并检查九带对各80个全局不同晶胞的分配与1000次连续条件采样。[合并检查](../../../runs/20261122/EXP-DAT-080_202611220010/overlay_validation.json)

候选由先前采样频谱预选，63/64不是随机晶胞的开隙率；记录母系也不等同于独立形貌族。该结果不证明生成器已学会频率条件。
