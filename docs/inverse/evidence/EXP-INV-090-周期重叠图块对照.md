---
title: EXP-INV-090 周期重叠图块对照
summary: 扩大周期窗口没有减少图块边界跳变，双相几何筛查通过数从 6 降至 0。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-090
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: v51 首种子 20262381，六个条件，每组 384 张，配对物理试算各 16 张
dataset_scope: v51 首种子 20262381，六个条件，每组 384 张，配对物理试算各 16 张
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/从几何编辑到可控逆向设计.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-090_202612140307
---

# 周期重叠图块对照

**扩大周期窗口没有减少图块边界跳变，双相几何筛查通过数从 6 降至 0。**

固定 8 像素步长、条件表、50,000 步训练、50 步 Euler 和采样噪声，将图块窗口从 8 扩到 12 像素。按周期取值，重叠位置按覆盖次数平均。参数从 729,664 增至 745,104。[对照协议](../../../experiments/research/EXP-INV-090-周期重叠图块.md)

| 指标 | 原始 DiT | 周期重叠 |
|---|---:|---:|
| 边界跳变率 | 8.32% | 9.49% |
| 内部跳变率 | 4.97% | 5.75% |
| 边界与内部之比 | 1.68 | 1.65 |
| 双相筛查通过 | 6/384 | 0/384 |
| MPB 命中 / 未命中 / 未判定 | 0 / 14 / 2 | 0 / 15 / 1 |

比值略降的同时，边界和内部的绝对跳变率都升高。固定噪声的物理小样本中两者均未交付。下一步将频域交互与简单低通分开比较，保留当前方案作为负对照。[原始 DiT](../../../runs/20261213/EXP-INV-089_202612132221/dit_flow/paired/metrics.json) · [重叠图块](../../../runs/20261214/EXP-INV-090_202612140307/paired/metrics.json)

[汇总证据](../../../runs/20261214/EXP-INV-090_202612140307/metrics.json) · [研究路线](../planning/从几何编辑到可控逆向设计.md)
