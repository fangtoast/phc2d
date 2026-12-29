---
title: EXP-INV-207 分步调频与边界选址
summary: 同样八次四点反馈下，两种固定顺序各达标 17 组，分步法 18 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-207
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 分步调频与边界选址
dataset_scope: 206 已揭盲 18 个母系，FEM 128 四点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-207_202612191735
---

# 分步调频与边界选址

**放宽修改量并反馈调节后，固定随机顺序也能调准大部分母系。** [206](EXP-INV-206-全池四点机会与选址损失.md) 的原池仅 7 组存在达标方案。现在每种策略各用八次四点求解。周期距离分层后，层内随机和按初始场排序都达到 17/18，逐步更新场为 18/18。平均中心绝对误差分别为 0.000528、0.000514 和 0.000072。四点下所有首选均开隙并覆盖目标。

在相同修改量下，按初始场选址比随机顺序的中心误差小的组数随修改量增加而下降。64、128、256 格分别为 14、12、9 组。初始场与随机顺序的平均误差依次为 0.01935 对 0.02010、0.01747 对 0.01779、0.01423 对 0.01426。这里只看中心偏差，随机顺序前两档各有一组闭隙。

事后匹配第四步累计净增减恰为 256 格的 7 组，在相同增减量下，分步法 7 组均比固定场顺序更接近目标，且编辑区域覆盖的有利带边初始能量均更大。4 组 B3 限制点改变，3 组不变。此子集按实现的修改量筛选，不能推断整体发生率。[逐例对照](../../../runs/20261219/EXP-INV-207_202612191735/matched.csv)

两种固定顺序均在 97 失利。移除 512 格后中心仍低于 0.486，目标为 0.49。同样移除 256 格，分步法覆盖初始 B4 限制点场能量的 14.05%，固定场顺序为 8.64%，中心分别为 0.46922 和 0.46262。分步法移除 382 格后达到 0.489993。这个案例适合用来研究位置与局部场变化，但三种策略也改变了选择步长和边界更新方式。需在相同候选和步长规则下检验更新场的贡献。

M9 18 核 75 秒。WSL Ubuntu meep_env 复核掩膜、嵌套顺序、步长与选择。结果限于四点，待 MPB 复核。

[方案](../../../experiments/research/EXP-INV-207-分步调频与边界选址.md) · [同量比较](../../../runs/20261219/EXP-INV-207_202612191735/probe.csv) · [首选](../../../runs/20261219/EXP-INV-207_202612191735/cases.csv) · [核验](../../../runs/20261219/EXP-INV-207_202612191735/verification.log)
