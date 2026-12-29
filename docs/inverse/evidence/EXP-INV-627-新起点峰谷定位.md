---
title: EXP-INV-627 新起点峰谷定位
summary: 87 个新起点中，四点搜索漏掉 41 个更高的第三带峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-627
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新起点峰谷定位
dataset_scope: 626 全部起点，192 FEM 全区网格及四轮局部加密。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-627_202612210232
---

# 新起点峰谷定位

同分辨率对照下，41/87 的第三带最高值比四个高对称点的最大值高出超过 10⁻⁷。第四带最低值未出现同阈值下的遗漏。全组起始带宽均非正。该结果只适用于按四点近闭隙条件筛出的样本，不能据此推断一般晶胞的漏峰概率。

保留全部起点进入五峰选址。后续比较在同一批结构上进行，单独复核终点能否开隙。

[逐例](../../../runs/20261221/EXP-INV-627_202612210232/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-627_202612210232/verified.sha256)

[方案](../../../experiments/research/EXP-INV-627-新起点峰谷定位.md) · [统计](../../../runs/20261221/EXP-INV-627_202612210232/metrics.json)
