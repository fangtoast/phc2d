---
title: EXP-INV-545 关键位置跨动作反转验证
summary: 59410 的位置对在四种后续动作下均使形状侧反转推迟、交互侧反转提前。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-545
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 关键位置跨动作反转验证
dataset_scope: 59410 同源两分支、四种后续动作，192 与 256 两网格各 64 步
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-545_202612202024
---

# 关键位置跨动作反转验证

将 (30,24) 处介质移到 (39,9) 后，形状侧首次投影反转推迟 12 至 16 步。交互侧做反向交换，反转提前 34 至 42 步。两网格均满足方向判据，八种组合都只反转一次且通过连续性检查。

| 原结构及位置处理 | 形状动作 | 只换去料 | 只换加料 | 交互动作 |
|---|---:|---:|---:|---:|
| 形状原结构 | 10 | 10 | 10 | 10 |
| 形状正向交换 | 25 | 22 | 25 | 22 |
| 交互原结构 | 55 | 47 | 54 | 46 |
| 交互反向交换 | 13 | 12 | 13 | 12 |

表中为 256 网格首次反转步数。192 网格形状侧正向交换的第 1、3 项为 26，其余与表中相同。步数表示逆介电常数插值位置，并非真实加工时间。首列动作参与选址，其他三列验证同一结构族内的迁移。546 另查全区带宽。

[逐例](../../../runs/20261220/EXP-INV-545_202612202024/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-545_202612202024/verified.sha256)

[方案](../../../experiments/research/EXP-INV-545-关键位置跨动作反转验证.md) · [统计](../../../runs/20261220/EXP-INV-545_202612202024/metrics.json)
