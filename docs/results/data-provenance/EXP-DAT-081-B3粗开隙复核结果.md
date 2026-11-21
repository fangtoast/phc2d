---
title: EXP-DAT-081 B3 粗开隙复核结果
summary: 对88个 B3 粗开隙候选进行密集 MPB 复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-081
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 88个 B3 开发候选的密集 MPB
dataset_scope: 已有81点 MPB 粗开隙预选候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-081_202611220020
---

# EXP-DAT-081 B3 粗开隙复核结果

88个 B3–B4 粗开隙候选中，70个通过稳定正带隙复核，其中38个可靠覆盖参考频率0.44。[逐晶胞复核](../../../runs/20261122/EXP-DAT-081_202611220020/refinement_results.json)

70个不同晶胞已合并至开发集，开发集共3068个不同晶胞，B3 认证数由543增至613；其中165个结构可靠覆盖0.44，来自165条记录母系。重新合并后核验了此前 B6 和 B7 共127条次级带对频谱，以及九带对各80个不同晶胞的分配。[真实数据检查](../../../runs/20261122/EXP-DAT-081_202611220020/b3_overlay_validation.json)

候选经 PWE 引导和81点粗开隙预选，70/88不是随机结构或生成器命中率；记录母系不能等同于独立形貌族。
