---
title: EXP-DAT-066 B3 其他频率主动选样
summary: 比较 B3 / 0.49 的模型选样与随机选样粗筛结果。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-066
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 先冻结模型与选样后的81点 MPB 对照
dataset_scope: 256个不同开发母体的 B3 / 0.49 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-066_202611212110
---

# EXP-DAT-066 B3 其他频率主动选样

在 B3–B4 / 0.49 的新候选池上，预先冻结每组64次查询后，81点 MPB 粗覆盖为模型选样 **21/64**、随机选样 **18/64**。两组选样有11个晶胞重叠，覆盖并集为33个。密集复核后，按每组64次原始查询计，模型组有15个、随机组有9个可靠覆盖，其中3个是两组共同选中且可靠覆盖的晶胞；仅粗覆盖者进入密集复核，粗筛未覆盖者未经逐一密集验证。[冻结选样](../../../runs/20261121/EXP-DAT-066_202611212110/selection/selection.json) · [查询结果](../../../runs/20261121/EXP-DAT-066_202611212110/results.json) · [密集对照](../../../runs/20261121/EXP-DAT-066_202611212110/dense_arm_comparison.json)

训练时的32个留出开发母体中有5个粗阳性，三个独立运行各自的三成员集成均检出2个，误报分别为10、11、10个。前瞻查询取三个运行各自的第一成员，故留出评估与查询所用集成不同。该验证集较小，表现提示该频率的模型还有较多误报，不能把 EXP-DAT-062 在0.46的结果推广到此频率。

这里针对0.49单独训练分类器；该结果不证明同一模型能够连续调频，也不是条件生成器筛选前的命中率。
