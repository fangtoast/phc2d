---
title: EXP-INV-176 新母系加密计时
summary: 两个计时母系的 15 个结构通过数值检查，正式组预估需 148 进程小时。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-176
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: M9 加密 MPB 计时与数值一致性
dataset_scope: 175 末两组的两个母体和 13 个推荐子体
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-176_202612191126
---

# 新母系加密计时

15 个结构的采样与分辨率误差均通过 0.0005 门槛。WSL Ubuntu 的 meep_env 核查了 135 个阶段、32026 个测点。计时组不参加方法比较。

M9 的 15 个单线程进程各处理一个结构。初始化约 37 秒，单例中位数 1760 秒，平均 1929 秒，最慢 2288 秒。作业总计 2325 秒，消耗 9.69 分配核时，每核时通过 1.55 例。

按均值外推，276 例约需 148 进程小时。沿用 169 的 24 个单线程进程动态取片，平衡长短任务。预计分配 155–190 核时，9 小时上限对应 216 核时。两个母系不足以刻画所有结构的耗时分布，按实际进度核对尾片。

[计时方案](../../../experiments/research/EXP-INV-176-新母系加密计时.md) · [计时指标](../../../runs/20261219/EXP-INV-176_202612191126/metrics.json) · [逐片核查](../../../runs/20261219/EXP-INV-176_202612191126/shard_ledger.csv) · [正式方案](../../../experiments/research/EXP-INV-177-新母系三任务验证.md)
