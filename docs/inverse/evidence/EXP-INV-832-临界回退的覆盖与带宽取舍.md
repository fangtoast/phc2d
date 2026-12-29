---
title: EXP-INV-832 临界回退的覆盖与带宽取舍
summary: 160 号回退保住覆盖，280 号回退损失部分带宽，207 号回退仍未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-832
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界回退的覆盖与带宽取舍
dataset_scope: 原样、方向、固定保护三者均可判的 358 个起点，三处改选仅作诊断。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-832_202612211501
---

# 临界回退的覆盖与带宽取舍

MPB 标称下原样、方向、固定保护分别覆盖 114、127、128 个，内缩后为 112、126、127 个。相对原样，内缩后方向新增 15 个、丢失 1 个，固定保护新增 15 个、未丢失。814 的较紧侧有限元查询没有改变方向推荐。

有限元中固定保护相对方向的平均覆盖得分减少 0.00307 个百分点，MPB 共同样本内缩后增加 0.00154 个百分点。160 号从方案 20 改到 36 保住覆盖，280 号两者均覆盖，保留原样带宽较窄。207 号方案 29 超出分辨率差阈值，两方案比较不计该例。等待 833 高分辨率敏感性分析。

[逐例](../../../runs/20261221/EXP-INV-832_202612211501/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-832_202612211501/verified.sha256)

[方案](../../../experiments/research/EXP-INV-832-临界回退的覆盖与带宽取舍.md) · [统计](../../../runs/20261221/EXP-INV-832_202612211501/metrics.json)
