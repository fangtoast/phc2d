---
title: EXP-INV-783 新噪声方向选址全区检验
summary: 方向交互在新噪声三任务九项比较中均改善平均得分，覆盖数与三种对照相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-783
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新噪声方向选址全区检验
dataset_scope: 336 个 B3–B4 TE 起点，56 组新噪声，目标 0.44 和 0.49。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-783_202612211057
---

# 新噪声方向选址全区检验

用原样场冻结推荐后，全区有限元核对 2016 个改后晶胞和 336 个原样。与只用总量相比，按方向分解使平均相对带宽提高 0.00335 个百分点，218 个共同开隙起点的中心绝对误差平均减少 0.00001577，未覆盖计零的相对带宽提高 0.00177 个百分点。三项配对区间下界均为正，对无共边项和共享系数的比较也通过。

七个选项中可开隙、可调准、可覆盖的起点分别有 218、32、138 个。方向法分别达到 218、32、137，与总量法相同。覆盖相对原样新增 19 个、损失 1 个。验证只涉及两个已知频率和固定候选。下一步检验扩大候选后能否增加可达数并保住旧命中。

M9 共 32 片，16 个双片作业均完成，分配约 407.25 核时。

[逐例](../../../runs/20261221/EXP-INV-783_202612211057/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-783_202612211057/verified.sha256)

[方案](../../../experiments/research/EXP-INV-783-新噪声方向选址全区检验.md) · [统计](../../../runs/20261221/EXP-INV-783_202612211057/metrics.json)
