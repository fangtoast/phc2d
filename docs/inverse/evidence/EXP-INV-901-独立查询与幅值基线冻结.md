---
title: EXP-INV-901 独立查询与幅值基线冻结
summary: 锁定八个相邻窗口查询、三个生成器和配对输入，尚未生成。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-901
evidence_level: data_acceptance
evidence_date: 2026-12-28
evidence_scope: 输入身份与查询排重
dataset_scope: 四个带对，每带对 800 个开发样本
author: fangtoast
validation_backend: not_applicable
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-901_202612280127
---

# 新查询检验什么

八个频率用于检验已排除条件区间内的局部迁移。三个 Flow 生成器的训练与验证条件表中均无同带对精确重复。结构可能重叠，区间与旧任务共享。以下数字是开发样本的带边覆盖数，生成评估尚未启动。[选点规则](../../../experiments/research/EXP-INV-901-独立查询与幅值基线冻结.md) · [冻结结果](../../../runs/20261228/EXP-INV-901_202612280127/results.json)

|带对|频率一|覆盖 /800|频率二|覆盖 /800|
|---|---:|---:|---:|---:|
|B1–B2|0.31627|155|0.26627|39|
|B2–B3|0.42627|327|0.47373|35|
|B3–B4|0.49373|131|0.45627|257|
|B4–B5|0.58627|136|0.62373|26|

独立拟合 13 维幅值基线 M1，沿用周期 CNN 的每带对 800 个开发样本。每带对核对 16 个样本的 NumPy 与 Torch 输出。三个先验分别绑定一组 64 个固定噪声，各方法复用同一输入。[资产与噪声摘要](../../../runs/20261228/EXP-INV-901_202612280127/metrics.json) 的 SHA-256 为 `d1081389a64ecfbabbf0725a776b8c3c2d1e00cda2caa78c0104a726aecad694`。

[计划表](../../../runs/20261228/EXP-INV-901_202612280127/history.csv)包含无引导、锁定的 A、周期 CNN 和小 PWE 共 6,144 个候选名额。开发选型结束后才运行。主要判断为新查询等权有效率差（PWE 减 CNN）的配对 95% 区间下界能否超过 −3 个百分点。按带对分层重抽查询，同步重抽先验和噪声，另报逐带剔除结果、成本与拓扑。三个先验限制了跨种子推断精度。
