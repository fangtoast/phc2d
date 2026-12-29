---
title: EXP-INV-038 B8 局部边界成对扰动
summary: 两组正反扰动使 B9 下沿反向移动，最接近的 #23 仍确认未覆盖 0.80。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-08
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-038
evidence_level: solver_replay
evidence_date: 2026-12-08
evidence_scope: 两张冻结母本的归档频谱与四张固定边界扰动的 WSL 密集 MPB
dataset_scope: EXP-INV-037 独立新噪声原始掩膜
validation_backend: wsl_mpb
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261208/EXP-INV-038_202612082117
---

<!--
  Record the paired B8 boundary perturbation.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-038 B8 局部边界成对扰动

**两组正反扰动均使全区 B9 下沿向相反方向移动。#23 的向内收缩把下沿抬高 0.000987，仍确认未覆盖 0.80。** 每张掩膜改动 8 像素，保留两相周期四邻域连通分量数。母本频谱按哈希复用，四张扰动在 WSL Ubuntu `meep_env` 中以同一密集 TE 协议求解，均通过数值门。[实验规格](../../../experiments/research/EXP-INV-038-B8局部边界成对扰动.md) · [逐张带边](../../../runs/20261208/EXP-INV-038_202612082117/paired_edges.csv)

| 晶胞 | B9(Γ) | 全区 max B8 | 全区 min B9 | 目标裕量 | 总不确定度 | 判定 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| #23 向外扩 | 0.797239 | 0.785719 | 0.797239 | −0.002761 | 0.000489 | 确认未中 |
| #23 向内收 | 0.799280 | 0.793437 | 0.799280 | −0.000720 | 0.000370 | 确认未中 |
| #11 向外扩 | 0.817542 | 0.796043 | 0.817542 | +0.003957 | 0.000300 | 确认命中 |
| #11 向内收 | 0.819129 | 0.797500 | 0.819129 | +0.002500 | 0.000320 | 确认命中 |

四张扰动的 B9 下沿仍在 Γ。两张母本上，材料向内收使 B9 下沿与 B8 上沿都上移，向外扩使两条带边都下移，频移均大于母本和扰动样本的总不确定度之和。#23 向内收时，B8 上沿升了 0.003480，超过 B9 下沿的升幅，带宽从 0.008335 缩至 0.005843。这段边界可用于移动带边，结果适用于这两个母本与固定的 8 像素扰动。[改动区域与带边图](../../../runs/20261208/EXP-INV-038_202612082117/paired_edges.png) · [四张验收](../../../runs/20261208/EXP-INV-038_202612082117/results.json)

本轮结束后，稳定交付优先检验训练种子与噪声批的作用。交叉复用 EXP-INV-037 中 20262381 未交付的噪声批和 20262382 已交付的噪声批，保留逐编号闭合与带边偏移计数。[逆向路线图](../../inverse/planning/README.md)

四张掩膜均在最后一档网格开始时续算，复用了此前三档已完成的网格。按实测耗时将预留从 6 调整至 11 分配 CPU 小时，实际分配 6.96 CPU 小时。训练和 GPU 卡时均为零。[算力账目](../../../runs/20261208/EXP-INV-038_202612082117/costs.json)
