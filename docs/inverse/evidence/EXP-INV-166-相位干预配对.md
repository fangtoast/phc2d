---
title: EXP-INV-166 相位干预配对
summary: 35/36 个母体找到符合预设匹配条件的三元组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-166
evidence_level: data_acceptance
evidence_date: 2026-12-19
evidence_scope: 干预几何与预测冻结，未求解子体
dataset_scope: 034 的 B3–B4 已开隙生成母体 36 个，v51 开发集拟合
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-166_202612190457
---

# 相位干预配对

36 个不同噪声组中有 35 个通过[配对条件](../../../experiments/research/EXP-INV-166-相位干预配对.md)。0.49、0.44 各 12/12，自由生成 11/12。母体 128 的 3909 个去重候选中没有达到正向相位阈值的编辑，保留为构造失败，不另补样。

每组的三种编辑都交换 32 对像素，保持两相贯通秩。与中性对照相比，模型预测正向编辑的带宽更大、负向更小。这个顺序来自选择条件，未检验真实带宽，也未排除其他几何变化的影响。

先取 124、214、537 三组计时，覆盖三种条件和三个种子。其余 32 组保留作固定检验。主比较为正向减负向的有符号带宽差，按噪声组报告均值、配对自举区间及反向例数。另报严格三项排序、上下带边相对母体的变化方向和极值换位。未收敛组单列，数值误差覆盖的差异记未决。计时组不参与主检验。

M9 在八核内用同八个母体比较 2、4、8 个单线程进程，八进程逐母体分发最快，较每片两个母体耗时低约 12%。WSL Ubuntu 的 meep_env 独立复核了掩膜摘要、面积、贯通秩、匹配阈值与预测。

[逐母体记录](../../../runs/20261219/EXP-INV-166_202612190457/history.csv) · [编辑及预测](../../../runs/20261219/EXP-INV-166_202612190457/metrics.json) · [掩膜](../../../runs/20261219/EXP-INV-166_202612190457/triplets.npz) · [计时与系数](../../../runs/20261219/EXP-INV-166_202612190457/results.json)
