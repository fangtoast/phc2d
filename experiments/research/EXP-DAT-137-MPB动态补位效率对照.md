---
title: EXP-DAT-137 MPB动态补位效率对照
summary: 用多于并发槽位的相同候选比较静态分片与共享队列的补位效率。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-130, EXP-DAT-136]
---

# EXP-DAT-137 MPB动态补位效率对照

EXP-DAT-136 的候选数与并发槽位相同，无法充分触发动态补位。本实验按新固定随机种子从 EXP-DAT-130 的277个候选中抽取128个：静态组固定分配为各64个，共享队列组由两个分配动态领取；每组都使用两个36核分配、每分配32个求解进程和相同 MPB 数值设置。[配置](../../configs/research/exp_dat_137_dynamic_backfill_benchmark.yaml) · [前次对照方案](EXP-DAT-136-MPB动态队列效率对照.md)

冻结掩膜、顺序和清单哈希；记录每组作业启动、结束、分配核时、实际 CPU 时间以及逐候选完成情况；核对逐候选身份、频谱、带边、数值门和目标命中。比较墙钟时间时披露作业启动间隔与服务器负载；有缺项、错误、结果差异或同组分配启动间隔超过120秒时，不宣称有效加速。认领中断不会自动重试。该试验重算历史结构，结果只说明本批和当时资源条件，不新增物理数据。证据保存于 `runs/20261122/EXP-DAT-137_202611221010/`。

128个候选均完成且结果在原容差内一致；本次共享队列墙钟时间比固定分片长约5.0%，分配核时多约6.1%。[对照结果](../../docs/results/data-provenance/EXP-DAT-137-MPB动态补位效率.md)
