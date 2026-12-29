---
title: EXP-INV-091 双域读出对照
summary: 可学习增益降低六个请求的图块边界跳变率，三组配对物理试算均无确认命中。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-091
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: v51 首种子 20262381，六个条件，每组 384 张，配对物理试算各 16 张
dataset_scope: v51 开发集与固定噪声
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/从几何编辑到可控逆向设计.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-091_202612140612
---

# 双域读出对照

**可学习增益在六个请求上都减少了图块边界跳变。三组各 16 张的 MPB 试算均未确认命中。**

[实验协议](../../../experiments/research/EXP-INV-091-双域读出对照.md)固定 DiT Flow 的条件表、训练步数、初始噪声和积分步数。两个新增读出都保留半径 8 以内的频率分量并使用相同的逐像素网络，可学习组额外训练 18 个增益参数。

| 指标 | 原始 DiT | 固定低通 | 可学习增益 |
|---|---:|---:|---:|
| 参数量 | 729664 | 729761 | 729779 |
| 训练秒数 | 1818 | 2524 | 2674 |
| 边界跳变率 | 8.32% | 7.72% | 7.40% |
| 内部跳变率 | 4.97% | 4.79% | 4.78% |
| 双相筛查通过数 | 6/384 | 3/384 | 10/384 |
| MPB 命中 / 未命中 / 未判定 | 0 / 14 / 2 | 0 / 15 / 1 | 0 / 14 / 2 |

按 64 个噪声编号配对重采样 10000 次，每次保留同编号的六个请求。可学习组相对固定低通的边界跳变率降低 0.311 个百分点，95% 分位区间为降低 0.208 至 0.419 个百分点。内部跳变率差值区间跨零。区间只反映固定检查点下的采样变化。两组训练与其他本机任务并行，耗时受资源竞争影响。

保留增益读出作为接缝对照。物理试算沿用未经几何筛选的编号，尚无法判断通过筛查的结构能否覆盖目标频率。后续调频优先比较已有命中的两种 U-Net。

[配对复算](../../../runs/20261214/EXP-INV-091_202612140612/metrics.json) · [原始 DiT](../../../runs/20261213/EXP-INV-089_202612132221/dit_flow/paired/metrics.json) · [固定低通](../../../runs/20261214/EXP-INV-091_202612140612/lowpass/paired/metrics.json) · [可学习增益](../../../runs/20261214/EXP-INV-091_202612140612/learned/paired/metrics.json) · [研究路线](../planning/从几何编辑到可控逆向设计.md)
