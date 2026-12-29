---
title: EXP-INV-852 独立组多步长与选址复核
summary: 新组调频从短步的 46 个增至六档条件回退的 67 个，内缩后从 44 个增至 64 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-852
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 独立组多步长与选址复核
dataset_scope: 同一生成器 61 组 366 个 B3–B4 起点，目标 0.44 与 0.49，MPB 复算 2346 个不同掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-852_202612212200
---

# 独立组多步长与选址复核

锁定选择后，六种调频方案有 361 个共同有效起点。调准要求带隙打开且中心频率与目标相差不超过 0.001。内缩将采样与分辨率误差之和从带隙两侧扣除。

| 方法 | 标称调准 | 内缩调准 | 内缩开隙 |
|---|---:|---:|---:|
| 原样 | 17 | 16 | 216 |
| 四八方向 | 46 | 44 | 222 |
| 六档方向 | 66 | 64 | 220 |
| 六档总量 | 64 | 62 | 218 |
| 绝对回退 | 67 | 64 | 224 |
| 条件回退 | 67 | 64 | 224 |

条件回退相对短步在内缩后新增 21 个调准、失去 1 个。两法均开隙的 221 例中心误差平均减少 0.001878，按噪声组重抽的校正区间为 [0.001668, 0.002075]。标称调准增量中 18 个来自 0.44，3 个来自 0.49。六档方向相对六档总量的中心误差也通过两种口径，调准只多 2 个。条件回退未超过绝对回退。

另有 362 个起点可作三任务比较。把候选从 7 个扩至 49 个时，两个模型的相对带宽和调频误差均通过预设比较。49 个候选下，方向法提高相对带宽，但内缩开隙与总量同为 227 个。调频时方向法内缩开隙少 1 个，该比较未通过。覆盖任务五项比较均未通过。后续分开研究位置和幅度，保留覆盖失败例。

M9 的 32 个分片共用 2227.78 分配核时。WSL 核对结构、逐点频谱、带边与数值判据。结论限于同一生成器的新噪声组。

[逐例](../../../runs/20261221/EXP-INV-852_202612212200/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-852_202612212200/verified.sha256)

[方案](../../../experiments/research/EXP-INV-852-独立组多步长与选址复核.md) · [统计](../../../runs/20261221/EXP-INV-852_202612212200/metrics.json)
