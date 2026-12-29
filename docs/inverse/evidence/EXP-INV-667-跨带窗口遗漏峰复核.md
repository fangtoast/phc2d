---
title: EXP-INV-667 跨带窗口遗漏峰复核
summary: 三个原样均在共同补点发现更高第三带峰，441348 的 12 点子集相对原样从负转正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-667
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨带窗口遗漏峰复核
dataset_scope: 665 两个窗口全路径相对 659 原样的新峰，三组五臂 14 点 MPB 与 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-667_202612210519
---

# 跨带窗口遗漏峰复核

667 用 665 的全部搜索路径检查 659 的原样谱。87 组中，第三带峰提高超过 10⁻⁵ 的有 3 组，第四带谷降低超过该值的有 0 组。下表按 MPB 与 FEM 各 256、320 四种计算取范围，单位为归一化频率百万分之一。

| 起点 | 新峰来自 | 原样峰升高 | 12 点子集相对原样，旧十点 | 加入四点后 | 同时补竞争峰谷的子集，加入四点后 |
|---|---|---:|---:|---:|---:|
| 352331 | 第三带窗口 | 129–183 | +258 至 +281 | +410 至 +441 | +641 至 +676 |
| 391488 | 第三带窗口 | 68–71 | +772 至 +778 | +742 至 +748 | +742 至 +748 |
| 441348 | 第四带窗口 | 579–600 | −54 左右 | +56 至 +73 | +164 至 +220 |

441348 的第三带在约 (−0.34926, 0.01471) 处进一步升高，原样受到的影响大于子集。661 的退步结论限于当时测点。补点后两者仍闭隙，带宽差改善不等于开隙。668 继续从新增位置追踪。预设比较保留原始数值，后续选点应同时记录一条搜索路径上两条能带的极值。

[逐组带宽](../../../runs/20261221/EXP-INV-667_202612210519/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-667_202612210519/verified.sha256)

[方案](../../../experiments/research/EXP-INV-667-跨带窗口遗漏峰复核.md) · [统计](../../../runs/20261221/EXP-INV-667_202612210519/metrics.json)
