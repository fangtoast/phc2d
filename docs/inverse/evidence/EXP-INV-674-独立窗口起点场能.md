---
title: EXP-INV-674 独立窗口起点场能
summary: 附加测点在两个起点找到更高的第三带频率，均仍闭隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-674
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口起点场能
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，120 个临界起点，四个分离竞争点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-674_202612210537
---

# 独立窗口起点场能

每组补查 60 个位置。192 FEM 中，517466 与 574974 在 673 的最高第三带频率均位于 (0, −0.5)。补查后，前者在 (0.014706, −0.213235) 处高出 0.000326，后者在 (−0.172794, −0.040441) 处高出 0.000608。两组原本均闭隙。这说明沿当前最高处细化仍可能漏掉远处竞争点，不能把离散最高点视为连续全区极值。

四个按顺序分离的竞争点相对原峰的频差中位数分别为 0.00155、0.00434、0.00724、0.01008。128 FEM 场能归一化偏差最大 1.58×10⁻¹³。沿用 672 的全部起点和方法，在 675 同时纳入原峰及竞争点，检验设计后带宽。M9 64 核运行 196 秒。

[逐组差值](../../../runs/20261221/EXP-INV-674_202612210537/contrast.csv) · [位置与场能](../../../runs/20261221/EXP-INV-674_202612210537/response.npz) · [核验](../../../runs/20261221/EXP-INV-674_202612210537/verified.sha256)

[方案](../../../experiments/research/EXP-INV-674-独立窗口起点场能.md) · [统计](../../../runs/20261221/EXP-INV-674_202612210537/metrics.json)
