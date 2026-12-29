---
title: EXP-INV-586 五峰设计的预留起点
summary: 131072 个新种子中 75 个通过竞争条件及几何去重，全部保留用于迁移检验。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-586
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 五峰设计的预留起点
dataset_scope: 紧接 575 的独立随机场种子，64 FEM 四点筛查
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-586_202612202306
---

# 五峰设计的预留起点

按 586 预设规则，75 个候选同时满足四点非正宽、接近开隙和第三带竞争条件。加入历史参考和本批前序结构后，周期平移与正方形对称下未发现 2% 以内的近重复，75 个全部保留。顺序、种子、掩膜及去重复查通过。

这些起点来自随机场，不能据此判断生成模型的贡献。587 重新定位原样峰谷，588 计算竞争点场，589 在同一批起点比较冻结方法。四点筛查不作为最终开隙结论。

[名单](../../../runs/20261220/EXP-INV-586_202612202306/ids.csv) · [核验](../../../runs/20261220/EXP-INV-586_202612202306/verified.sha256)

[方案](../../../experiments/research/EXP-INV-586-五峰设计的预留起点.md) · [统计](../../../runs/20261220/EXP-INV-586_202612202306/metrics.json)
