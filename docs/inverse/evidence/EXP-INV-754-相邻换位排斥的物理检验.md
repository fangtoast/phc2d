---
title: EXP-INV-754 相邻换位排斥的物理检验
summary: 固定交互法推荐次数后减少共边提高平均有符号频宽，直接禁止共边的三种规则均未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-754
evidence_level: physical_validation
evidence_date: 2026-12-21
evidence_scope: 相邻换位排斥的物理检验
dataset_scope: B3–B4 TE，介电常数 1/8.9，已见起点的七臂 MPB 复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-754_202612210911
---

# 相邻换位排斥的物理检验

120 个起点中有 117 个七臂共同有效。相对线性规则，禁止新增共边、禁止移除共边和同时禁止的平均有符号频宽差分别为 11.75、−34.17 和 −44.10 个归一化频率百万分之一，98.75% 区间均跨零。保守开隙数从 39 分别变为 37、39 和 37。

给定交互法推荐次数，最少共边相对同次数线性选址的平均差为 34.60，区间 [4.08,66.41]，两者均有 39 个保守开隙。超过两侧误差和的胜负各一例。该结果依赖额外的次数信息。765 将固定为两次，比较方向校正与简单排斥规则。

[七臂配对](../../../runs/20261221/EXP-INV-754_202612210911/paired.csv)

[逐例](../../../runs/20261221/EXP-INV-754_202612210911/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-754_202612210911/verified.sha256)

[方案](../../../experiments/research/EXP-INV-754-相邻换位排斥的物理检验.md) · [统计](../../../runs/20261221/EXP-INV-754_202612210911/metrics.json)
