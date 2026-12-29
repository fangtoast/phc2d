---
title: EXP-INV-167 干预求解计时
summary: 六核内单线程多进程的吞吐最高，四种配置带边相关频率一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-167
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: M9 稀疏 MPB 计时与复核，未判定带隙
dataset_scope: 166 保留的三个计时组，母体及子体共 12 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-167_202612190527
---

# 干预求解计时

M9 六核内，分辨率 128 下六个单线程进程最快。四种配置在同一批 96 个波矢上的 B3、B4 频率最大绝对差为 2.98×10⁻⁸，低于 10⁻⁵。WSL Ubuntu 的 meep_env 已核对 60 份分片、任务摘要及频率差。

| 进程 × 线程 | 每片结构数 | 墙时（秒） | 波矢每秒 |
|---|---:|---:|---:|
| 3 × 1 | 1 | 35.34 | 2.72 |
| 6 × 1 | 1 | 23.25 | 4.13 |
| 6 × 1 | 2 | 22.82 | 4.21 |
| 3 × 2 | 1 | 34.33 | 2.80 |

每种设置只测一次，计入进程启动。最快配置在 192 分辨率用时 77.03 秒。整项作业含环境初始化用时 247 秒，分配约 0.412 核时。短批中每片一例与两例仅差 0.43 秒。[九个子体加密试算](../../../experiments/research/EXP-INV-168-相位干预试算.md)采用一例一片，避免尾片串行。三个计时组始终不参加主检验。

[计时设计](../../../experiments/research/EXP-INV-167-干预求解计时.md) · [逐例耗时](../../../runs/20261219/EXP-INV-167_202612190527/metrics.json) · [核验](../../../runs/20261219/EXP-INV-167_202612190527/verification.log)
