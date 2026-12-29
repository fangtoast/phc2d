---
title: EXP-INV-662 多峰子集独立求解搜索
summary: 自由子集相对全换位有改善，相对前缀的差异均在误差和以内。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-662
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 多峰子集独立求解搜索
dataset_scope: 正方晶格 B3–B4 TE 1/8.9，87 个开发起点四臂独立 MPB 搜索。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-662_202612210510
---

# 多峰子集独立求解搜索

85 组四臂共同有效。自由子集通过预设趋势检验。原样、全换位、前缀、自由子集分别有 1、1、2、2 组未决。共同有效组中正宽数为 31、32、33、33，保守正宽为 26、31、32、32。

| 自由子集相对 | 平均带宽差（归一化频率百万分之一） | 胜 / 负 | 差超过双方误差之和的胜 / 负 |
|---|---:|---:|---:|
| 原样 | +792.29 | 84 / 1 | 53 / 0 |
| 全换位 | +64.27 | 9 / 3 | 3 / 0 |
| 前缀 | +14.60 | 8 / 2 | 0 / 0 |

311359 全换位闭隙，前缀和子集均保住带隙。402834 子集与前缀相同，均略低于原样。441348 子集优于原样但仍闭隙，与补查竞争峰后的方向一致。样本已经用于开发，尚不能认定自由组合在新结构上优于前缀。下一步用 671 检查补充峰谷是否改变这一判断。

[逐例](../../../runs/20261221/EXP-INV-662_202612210510/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-662_202612210510/verified.sha256)

[方案](../../../experiments/research/EXP-INV-662-多峰子集独立求解搜索.md) · [统计](../../../runs/20261221/EXP-INV-662_202612210510/metrics.json)
