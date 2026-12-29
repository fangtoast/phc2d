---
title: EXP-INV-171 母体场方向预测
summary: 母体场与相位公式在 31 组给出相同带宽方向，母体 13 预测相反。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-171
evidence_level: data_acceptance
evidence_date: 2026-12-19
evidence_scope: 母体有限元场和一阶预测冻结，未评价子体频率
dataset_scope: 169 固定检验组的 32 个母体、96 个编辑
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-171_202612190657
---

# 母体场方向预测

在[相位公式选出的干预](EXP-INV-166-相位干预配对.md)中，母体场一阶估计有 31/32 组预测正向编辑比负向编辑的带宽更大。**母体 13 是区分两种解释的关键案例**，128 网格上的一阶带宽差为 −0.009938，64 网格为 −0.009950。两种预测使用相同的编辑，方向一致率不能作为物理验证准确率。

两级网格均有 23/32 组预测上带边差的绝对值更大。96 个编辑共 192 个单带边预测均未随网格变号。所取母体极值点的最小相邻模间距超过 0.031。编辑后仍可能换位或接近简并。

[169 固定检验](../../../experiments/research/EXP-INV-169-相位干预固定检验.md)已在运行，本次追加分析只读取母体频谱、母子体几何和既定清单。待回传完整结果后，比较一阶估计、相位公式与零位移基线，保留母体 13 和其他反例。固定主检验保持不变。

M9 沿用[170 计时配置](EXP-INV-170-固定带边场响应.md)，六进程单线程、每片两项，128 项计算用时 3.79 秒，含环境准备分配约 0.083 核时。WSL Ubuntu 的 meep_env 核对输入输出摘要、各场归一化和全部一阶预测。

[实验设计](../../../experiments/research/EXP-INV-171-母体场方向预测.md) · [预测清单](../../../runs/20261219/EXP-INV-171_202612190657/history.csv) · [统计及预测摘要](../../../runs/20261219/EXP-INV-171_202612190657/metrics.json) · [核验](../../../runs/20261219/EXP-INV-171_202612190657/verification.log)
