---
title: EXP-DAT-137 MPB动态补位效率
summary: 128个候选的单次对照中动态队列比固定分片慢约5%。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-137
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: M9上128个相同候选、同配置的静态分片与共享队列对照
dataset_scope: 已有EXP-DAT-130候选的重算
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-137_202611221010
---

# EXP-DAT-137 MPB动态补位效率

在本批128个相同候选和相同并发预算下，共享队列比固定分片慢约5.0%，分配核时多约6.1%；本次没有观察到加速。[逐候选和作业对照](../../../runs/20261122/EXP-DAT-137_202611221010/benchmark_comparison.json)

| 方式 | 并发核数 | 墙钟时间 | 分配核时 | 累计CPU核时 |
|---|---:|---:|---:|---:|
| 静态分片 | 72 | 6,145秒 | 121.02 | 96.80 |
| 共享队列 | 72 | 6,453秒 | 128.40 | 108.42 |

两组作业同时启动，队列完成128个候选且无遗漏或失败。逐候选身份、数值门和目标命中一致；最大带边差为0，最大频谱差约1.50×10⁻⁶，低于预设容差。该批确实触发了候选补位，但各组使用共享集群不同计算节点，未记录节点同期负载；单次对照不足以区分节点负载、候选耗时和队列开销的影响，也不能外推所有规模。当前保留固定分片作为生产基线，后续若要采用动态队列，应在代表性工作负载上复验墙钟和核时。[作业统计](../../../runs/20261122/EXP-DAT-137_202611221010/slurm_accounting.txt) · [实验方案](../../../experiments/research/EXP-DAT-137-MPB动态补位效率对照.md)
