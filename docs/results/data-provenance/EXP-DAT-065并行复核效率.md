---
title: EXP-DAT-065 并行复核效率
summary: 比较相同 MPB 精细协议下不同并行晶胞数的实际吞吐量。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-065
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: M9 上 B9 / 0.85 三个精细复核任务
dataset_scope: 相同协议下不同的开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-065_202611212100
---

# EXP-DAT-065 并行复核效率

同为36核、相同密集 MPB 协议，32个晶胞并行任务实际完成32个，耗时2,284秒、CPU 利用率约77%；此前两个各8个晶胞并行任务分别耗时1,141秒和1,449秒，CPU 利用率约21%和19%。按总晶胞数除以总耗时比较，32个并行的吞吐量约为这两批的 **2.27倍**。[计算与任务标识](../../../runs/20261121/EXP-DAT-065_202611212100/throughput_comparison.json)

各任务处理不同结构，因此这是同协议、同带对的观察性吞吐对比，不是同一结构的配对实验。新的分片只改变同时处理的晶胞数量，未改变波矢网格、分辨率或数值门；后续继续记录内存、失败数和实际吞吐量。
