---
title: EXP-INV-040 B8 带边代理引导
summary: 小步代理引导在同噪声 64 张中未交付覆盖 0.80 的晶胞，#23 的 WSL 独立复核与 M9 一致。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-040
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 20262381 单检查点、64 条固定噪声的弱引导与无引导配对，M9 密集频谱及 #23 的 WSL 独立复核
dataset_scope: EXP-DAT-195/v51，B8–B9，目标频率 0.80
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-040_202612090133
  - runs/20261208/EXP-INV-037_202612081007
---

<!--
  Record the paired B8 sampled-band guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-040 B8 带边代理引导

**小步引导未在该批 64 张原始输出中交付 0.80 确认解。** 相同检查点、初始噪声和后验随机流下，无引导与引导均为 0 张确认覆盖；引导后 59 张确认未中、5 张未判定。这里的批次判定来自 M9 密集 MPB；预先固定的 #23 经 WSL 独立复核仍确认未中。[实验规格](../../../experiments/research/EXP-INV-040-B8带边代理引导小试.md) · [逐候选配对](../../../runs/20261209/EXP-INV-040_202612090133/paired_candidates.csv)

| 条件 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭隙 | 开隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 无引导 | 0 | 58 | 6 | 7 | 50 | 7 |
| 代理引导，单步上限 0.04 | 0 | 59 | 5 | 7 | 51 | 6 |

64 张中 50 张硬掩膜完全相同，14 张改变 1–3 像素。零引导重放的连续输出和硬掩膜均与存档逐值相同。对 14 张变化掩膜，1 张的 B8 上沿、4 张的 B9 下沿变化超过母子总不确定度之和；这 5 个变化的方向均与代理预测一致。分母很小，不足以推断一般梯度可靠性。[采样与身份](../../../runs/20261209/EXP-INV-040_202612090133/sampling_validation.json) · [配对汇总](../../../runs/20261209/EXP-INV-040_202612090133/paired_summary.json) · [晶胞及带边变化图](../../../runs/20261209/EXP-INV-040_202612090133/paired_guidance_edges.png)

基线最接近目标的 #23 改变 2 像素，其 B9 下沿从 0.798292 上移至 0.798946，变化 0.000654，高于两次求解的不确定度之和 0.000289；但新下沿仍低于 0.80，确认未中。WSL 独立密算的上下带边与 M9 最大差为 5.96×10⁻⁸，判定一致。[独立复核](../../../runs/20261209/EXP-INV-040_202612090133/wsl_crosscheck.json) · [网格对照](../../../runs/20261209/EXP-INV-040_202612090133/grid_parity_partial.json)

14 张新增掩膜在 M9 预留 25.33、实际分配 7.72 CPU 小时；WSL 预留 4、实际分配 1.17 CPU 小时。采样、轨迹诊断和代理回放约占 0.0589 GPU 卡时。轨迹诊断重放一组 16 条，终点逐值一致；`t=99` 与终点分别相差 11 和 9 个硬像素，未观察到大量硬像素变化在后段消失。[算力账目](../../../runs/20261209/EXP-INV-040_202612090133/costs.json) · [轨迹诊断](../../../runs/20261209/EXP-INV-040_202612090133/trajectory_diagnostic.json)

**下一步：** 结束这档小试。更强单步引导已按同噪声冻结为独立对照；只有确认解才进入三个训练种子的独立噪声复验，并检查原调频能力。[引导强度对照](../../../experiments/research/EXP-INV-041-B8引导强度对照.md)
