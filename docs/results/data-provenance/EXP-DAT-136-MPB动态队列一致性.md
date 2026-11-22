---
title: EXP-DAT-136 MPB动态队列一致性
summary: 64个相同候选的静态分片和动态队列物理结果一致，补位效率需另行验证。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-136
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: M9上64个相同候选、同配置的静态分片与共享队列对照
dataset_scope: 已有EXP-DAT-130候选的重算
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-136_202611221000
---

# EXP-DAT-136 MPB动态队列一致性

64个候选在静态分片和共享队列中全部完成；逐候选身份、数值门和目标命中一致，最大带边差为0，最大频谱差约为1.14×10⁻⁶，低于预设容差。[逐候选对照](../../../runs/20261122/EXP-DAT-136_202611221000/benchmark_comparison.json)

| 方式 | 并发核数 | 墙钟时间 | 分配核时 | 累计CPU核时 | CPU核时占比分配核时 |
|---|---:|---:|---:|---:|---:|
| 静态分片 | 72 | 2,897秒 | 53.59 | 42.05 | 78.5% |
| 共享队列 | 72 | 2,840秒 | 55.82 | 44.37 | 79.5% |

CPU核时采用 Slurm 作业累计 CPU 时间，分配核时为各作业分配核数乘以运行时长之和；占比是该批资源使用的粗略指标，不直接表示求解器效率。[作业统计](../../../runs/20261122/EXP-DAT-136_202611221000/slurm_accounting.txt)

两组均同时启动，但候选数恰好等于64个并发求解位置，没有充分触发后续候选补位。上述单批耗时不能证明动态补位提速；各作业位于共享集群且运行时间不同。128个候选的[后续对照](../../../experiments/research/EXP-DAT-137-MPB动态补位效率对照.md)正在检验补位效率。该试验重算既有结构，不新增物理数据。
