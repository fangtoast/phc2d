---
title: EXP-INV-666 竞争峰选组全区验证
summary: 按原定搜索同时补竞争峰谷减少一次退步，单补竞争峰六次改变均提高带宽，结果受测点限制。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-666
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰选组全区验证
dataset_scope: 87 个已见起点，五种方案共享末轮十点，192 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-666_202612210516
---

# 竞争峰选组全区验证

同时补竞争峰谷通过预定开发目标。相对 12 点子集，退步从 2 降至 1，正宽保持 35，平均有符号带宽提高 6.78 个归一化频率百万分之一。均值区间仍跨零。

| 相对 12 点子集 | 胜 / 负 | 平均差及描述性 95% 区间（百万分之一） | 低于原样 |
|---|---:|---:|---:|
| 单补竞争峰 | 6 / 0 | +8.48 [1.47, 17.91] | 0 |
| 单补竞争谷 | 2 / 4 | −6.32 [−22.27, 5.09] | 2 |
| 同时补两者 | 6 / 4 | +6.78 [−3.67, 18.35] | 1 |

402834 的子集相对原样从 −124 改善到 +140。441348 单补峰选择原样，同时补峰谷比原样低 154。667 发现第四带搜索路径上还有第三带更高点，441348 的符号取决于搜索位置。669 对全部方案合并窗口再检查，单补峰的观察优势需另取新起点确认。

[逐组结果](../../../runs/20261221/EXP-INV-666_202612210516/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-666_202612210516/verified.sha256)

[方案](../../../experiments/research/EXP-INV-666-竞争峰选组全区验证.md) · [统计](../../../runs/20261221/EXP-INV-666_202612210516/metrics.json)
