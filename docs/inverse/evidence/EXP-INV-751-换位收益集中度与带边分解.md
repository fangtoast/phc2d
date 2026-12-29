---
title: EXP-INV-751 换位收益集中度与带边分解
summary: 全部交互法相对线性法有 53 例频宽上升，其中 49 例减少了换位数。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-751
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位收益集中度与带边分解
dataset_scope: 722 的 117 个共同有效起点，按原 MPB 频谱事后分解。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-751_202612210903
---

# 换位收益集中度与带边分解

近邻、全部交互和联合模型相对线性法的有符号频宽增减数依次为 43/3、53/3、20/6。按频宽差的符号计数，超过误差和的明确胜负仍以 722 为准。三法增益最高的均为 214001576863，分别占净增益 13.7%、12.7% 和 32.1%。分别删除增益最高三例后的平均差仍为正，放大一百万倍后为 38.57、44.17 和 8.51，仅作描述。

主例线性法七组换位、近邻和联合模型五组、全部交互四组。全部交互使下带边从 (0,−0.5) 转到 Γ，频率降低 0.000417，M 点上带边升高 0.000509。频宽从 0.007182 增至 0.008108，差值超过误差和 0.000386。近邻方案的下带边位置保持不变，频宽达到 0.008094，说明此例扩隙不必发生同样的带边转移。

全部交互法的 56 个非零差值中，52 个减少换位、3 个等量、1 个增加。752 将分别固定两种方法建议的换位数，区分少做换位与改变选址的作用。

[逐例](../../../runs/20261221/EXP-INV-751_202612210903/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-751_202612210903/verified.sha256)

[方案](../../../experiments/research/EXP-INV-751-换位收益集中度与带边分解.md) · [统计](../../../runs/20261221/EXP-INV-751_202612210903/metrics.json)
