---
title: EXP-INV-248 竞争带边联合选址
summary: 固定修改量后，联合选址在第 18 步改变七组位置，四点裕量均提高，命中数仍为 14/16。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-248
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 竞争带边联合选址
dataset_scope: 247 的 16 个第 18 步状态与两组补充诊断
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-248_202612192159
---

# 竞争带边联合选址

逐个选取边界像素时，每次重新比较四个位置的上下带边，相对始终跟随原极值，在 16 个第 18 步状态上平均增加 0.000587 的四点目标裕量。7 组改变设计且裕量升高，9 组相同。两种选址均覆盖 14 组。与 245 原动作比，联合组裕量 15 组提高、1 组持平，命中数也相同。

母系 38 第 18 步的裕量从固定选址的 −0.009069 提高至 −0.006291，仍未命中。补充的第 24 步两种选址均未超过原动作。40 第 22 步则从固定选址的 0.003853 降至 0.002606。36 第 18 步两法推荐相同。结果提示逐点竞争可能影响具体位置选择，未证明能改善独立设计成功率。

[249](../../../experiments/research/EXP-INV-249-联合选址分歧全区复核.md) 将核对全部九处分歧。M9 运行 46 秒，共 0.102 核时。

[方案](../../../experiments/research/EXP-INV-248-竞争带边联合选址.md) · [逐例](../../../runs/20261219/EXP-INV-248_202612192159/cases.csv) · [统计](../../../runs/20261219/EXP-INV-248_202612192159/metrics.json) · [核验](../../../runs/20261219/EXP-INV-248_202612192159/verification.log)
