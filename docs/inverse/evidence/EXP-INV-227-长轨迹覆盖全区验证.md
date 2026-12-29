---
title: EXP-INV-227 长轨迹覆盖全区验证
summary: 完整策略延长至 24 步后，32 个开发母系中 30 个确认覆盖，1 个未覆盖，1 个未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-227
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 长轨迹覆盖全区验证
dataset_scope: B3–B4 TE，目标 0.44 或 0.49，开发母系 32 个，64 个新增 MPB 结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-227_202612192034
---

# 长轨迹覆盖全区验证

保留 24 步完整策略进入独立验证。原有 17 个确认覆盖全部保留，四点新增 14 个中全区确认 13 个。完整策略第 8 步和第 24 步的推荐在 30 个共同可判母系上，覆盖得分全部提高。延长步数增加了预算，同步数的动作对照单列。

| 方法 | 确认覆盖 / 可判 | 平均覆盖相对带隙（未覆盖计零） |
|---|---:|---:|
| 完整 8 步 | 17 / 31 | 0.06355 |
| 完整 24 步 | 30 / 31 | 0.13692 |
| 单带单向 8 步 | 15 / 32 | 0.03483 |
| 单带单向 24 步 | 17 / 31 | 0.05308 |

完整策略延长搜索的平均配对增益为 0.07582，同时区间为 0.05331 至 0.09925。相同 24 步预算下，完整策略相对单带单向提高 0.08621，区间为 0.06580 至 0.10547。单带单向延长也提高 0.01713，区间为 0.00716 至 0.02910。保守口径三项仍为正。单带单向的 24 步结果有 5 次四点覆盖未获全区支持，另有母系 29 未决。

[偏差核对](../../../runs/20261219/EXP-INV-227_202612192034/edge_check.log)显示，完整策略母系 23 在八步时未决，24 步的 MPB 四点下带边 0.48673，加密后为 0.49182，超过目标 0.49。母系 30 的 24 步分辨率误差 0.000871，超过 0.0005，保留未决。

[方案](../../../experiments/research/EXP-INV-227-长轨迹覆盖全区验证.md) · [逐例](../../../runs/20261219/EXP-INV-227_202612192034/cases.csv) · [覆盖变化](../../../runs/20261219/EXP-INV-227_202612192034/transitions.log) · [统计](../../../runs/20261219/EXP-INV-227_202612192034/metrics.json) · [核验](../../../runs/20261219/EXP-INV-227_202612192034/verification.log)
