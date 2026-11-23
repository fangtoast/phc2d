---
title: EXP-DAT-083 B2 粗开隙复核结果
summary: 对320个 B2 粗开隙候选进行密集 MPB 复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-083
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 320个 B2 开发候选的密集 MPB
dataset_scope: 已有81点 MPB 粗开隙预选候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-083_202611220040
---

# EXP-DAT-083 B2 粗开隙复核结果

320个 B2–B3 粗开隙候选均通过稳定正带隙复核，其中81个可靠覆盖参考频率0.40。[逐晶胞复核](../../../runs/20261122/EXP-DAT-083_202611220040/refinement_results.json)

320个不同晶胞已合并至开发集，开发集共3388个不同晶胞，B2 认证数由744增至1064；其中506个结构可靠覆盖0.40，来自495条记录母系。重新合并后核验了此前329条次级带对频谱、九带对各80个不同晶胞的分配和1000次连续条件采样。[真实数据检查](../../../runs/20261122/EXP-DAT-083_202611220040/overlay_validation.json)

1064个是开发侧认证数，正式数据集仍须满足预先锁定的训练、验证和测试划分以及全局唯一分配，不能据此宣布每带对1000个的目标已完成。

这些候选按已有81点粗带隙预选并跨频率分层，320/320不是随机结构或生成器的命中率；记录母系不能等同于独立形貌族。
