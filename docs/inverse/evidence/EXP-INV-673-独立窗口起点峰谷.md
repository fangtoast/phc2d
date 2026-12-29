---
title: EXP-INV-673 独立窗口起点峰谷
summary: 120 个临界起点中，四点检查漏掉 54 个第三带高峰，第四带未见对应遗漏。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-673
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立窗口起点峰谷
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，672 的全部 120 个随机场起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-673_202612210536
---

# 独立窗口起点峰谷

192 FEM 在 17×17 网格、四个高对称点及四轮局部细化上均未发现正宽起点。相对同分辨率四点结果，第三带最高频增加超过 1e-7 的有 54 组，超过 0.0005 的有 51 组，最大增加 0.016054。第四带最低频降低超过 1e-7 的有 0 组。

这批样本按第三带近竞争和临界闭隙条件入选，不能由此推断一般晶胞中第三带更容易漏判。下一步保留全部起点，在相同预算下比较竞争峰谷选点。M9 32 片共分配 34.81 核时，WSL Ubuntu meep_env 已核验。

[逐例](../../../runs/20261221/EXP-INV-673_202612210536/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-673_202612210536/verified.sha256)

[方案](../../../experiments/research/EXP-INV-673-独立窗口起点峰谷.md) · [统计](../../../runs/20261221/EXP-INV-673_202612210536/metrics.json)
