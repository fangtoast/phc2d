---
title: EXP-INV-213 外部母系几何隔离
summary: 54 个几何筛查通过者均在 025 的扩充训练导出中，全部排除。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-213
evidence_level: data_acceptance
evidence_date: 2026-12-19
evidence_scope: 外部母系几何隔离
dataset_scope: 26 个历史 B3 开发来源的 898 条记录，仅身份与掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-213_202612191758
---

# 外部母系几何隔离

**本批没有可作为独立验证的母系。** 898 条历史 B3 记录先排除 v51 同组或同掩膜，余 147 条。扩充多带开发库再排除 93 条。剩余 54 条与 10003 个参考掩膜及彼此之间均无差异不超过 2% 的周期平移或 D4 匹配。

追加核对 025 的 9626 个训练导出掩膜，54 条的组号、几何键和掩膜字节全部匹配。进入导出并不能确定某次训练实际抽到这些结构，但已不足以支持独立性。因此改用 [214 新随机场](EXP-INV-214-新随机场母系.md)，增加整份导出作对照。

[方案](../../../experiments/research/EXP-INV-213-外部母系几何隔离.md) · [来源](../../../runs/20261219/EXP-INV-213_202612191758/sources.csv) · [几何结果](../../../runs/20261219/EXP-INV-213_202612191758/results.json) · [训练导出匹配](../../../runs/20261219/EXP-INV-213_202612191758/history.json) · [核验](../../../runs/20261219/EXP-INV-213_202612191758/verification.log)
