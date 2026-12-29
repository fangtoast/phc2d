---
title: EXP-INV-886 连续边界等面积加减料
summary: 366 个原样中 56 个通过双向偏移几何筛查，全部能构造等面积连续加料和去料。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-886
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 连续边界等面积加减料
dataset_scope: 850 开发组，方形周期晶胞，材料相对介电常数固定为 1 和 8.9。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-886_202612220846
---

# 连续边界等面积加减料

标称几何筛查保留 109 个，边界向内和向外各偏移一格后保留 56 个，分属 34 个噪声组。对每个起点放置半径为晶格常数 1/16 的圆形模板。每个差集恰有 24 格且四连通，在三种工况下均含完整的 3×3 块。筛查检验了介质双向贯通、孔数、孔面积和对角接触，没有测量实际线宽和刻蚀分辨率。

按原场差分规则推荐加料 12 个、去料 44 个，总场规则分别推荐 18、38 个。[筛查表](../../../runs/20261222/EXP-INV-886_202612220846/screen.csv) 保留全部起点。此处仅锁定几何，不能证明能带改善或实际可制造。

[逐例](../../../runs/20261222/EXP-INV-886_202612220846/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-886_202612220846/verified.sha256)

[方案](../../../experiments/research/EXP-INV-886-连续边界等面积加减料.md) · [统计](../../../runs/20261222/EXP-INV-886_202612220846/metrics.json)
