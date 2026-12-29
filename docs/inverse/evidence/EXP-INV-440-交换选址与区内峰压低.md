---
title: EXP-INV-440 交换选址与区内峰压低
summary: 选址交换比匹配随机交换更能缩小区内峰超额，七号暴露四点参照换位
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-440
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换选址与区内峰压低
dataset_scope: 15 个标记开发起点，192 网格有限点 FEM 回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-440_202612201258
---

# 交换选址与区内峰压低

在相位和四邻居数匹配的随机对照下，选址交换对固定两点频差的平均降幅多 0.002333，97.5% 区间 [0.000639, 0.004120]，12/15 例占优。允许峰位随结构变化后，第三带 130 点峰高出四点峰的幅度平均多降 0.003085，区间 [0.001913, 0.004333]，15/15 例占优。两项均通过开发判据。只保留增料、只保留减料和完整交换时，后一降幅均值依次为 0.002702、0.000666 和 0.003157。每个起点只有一组匹配随机对照。

7 号恰好说明两种降幅会相反。交换使原十三点峰与 Γ 的频差增大 0.000356，但四点最高点由 Γ 换到 (0, −0.5)，有限点峰超额从 0.001651 降至零。单独增料也触发四点换位，单独减料使峰超额升至 0.002517。[435 全区 MPB](EXP-INV-435-双向调节开隙全区复核.md) 在约 (−0.2021, 0.0303) 仍有高出四点峰 0.000471 的第三带峰，未能开隙。后续应检查多个竞争区域，区分选点遗漏和求解器差异。

原样一阶场响应对交换的固定频差变化方向判对 14/15，平均预估降幅 0.001030，实算 0.002200。随机对照方向也判对 14/15，方向吻合不能证明选址最优。

[逐例拆分](../../../runs/20261220/EXP-INV-440_202612201258/split.csv) · [核验](../../../runs/20261220/EXP-INV-440_202612201258/verified.sha256)

[方案](../../../experiments/research/EXP-INV-440-交换选址与区内峰压低.md) · [统计](../../../runs/20261220/EXP-INV-440_202612201258/metrics.json)
