---
title: EXP-INV-359 目标换位全区复核
summary: 两个选定案例分别显示保留原样和按上带边选址对目标频率的价值。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-359
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 目标换位全区复核
dataset_scope: 358 起点 13 与 28 的八个不同掩膜
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-359_202612200628
---

# 目标换位全区复核

## 目标 0.49 的全区复核

[358](EXP-INV-358-小改响应预测大改选址.md) 起点 13 保留原样的裕量为 0.002753。按带宽和上带边都选到动作 12，裕量为 −0.002969。另三个编辑仍命中，但裕量均小于原样。

起点 28 的原样未命中。按带宽选出的动作 2 带宽为 0.015235，裕量为 −0.001499。按上带边选出的动作 11 带宽较小，为 0.013572，却覆盖目标，裕量为 0.001942。最大化带宽与覆盖指定频率需要分别评价。

八个掩膜都通过采样与分辨率判据，裕量绝对值均大于两项误差之和。两个起点按已知四点结果选取，只解释目标冲突，不能估计整体胜率。M9 作业 8838911 使用 8 核 1752 秒。WSL 已核验有限全区网格及局部加密的 MPB 频谱和分片。

[方案](../../../experiments/research/EXP-INV-359-目标换位全区复核.md) · [逐例](../../../runs/20261220/EXP-INV-359_202612200628/cases.csv) · [核验](../../../runs/20261220/EXP-INV-359_202612200628/design.sha256)
