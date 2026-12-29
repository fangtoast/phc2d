---
title: EXP-INV-853 方向选址与实测频移差
summary: 同向同点数仅换一个位置时，方向法在 51 个共同开隙案例中有 45 个更接近目标，两法均调准 13 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-853
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 方向选址与实测频移差
dataset_scope: 845 同批开发组，模型自行选出的分歧对。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-853_202612212205
---

# 方向选址与实测频移差

六档方向法与总量法在 358 个共同有效起点中有 154 个选择不同。138 个同向同点数，其中 63 个只替换一个位置，61 个改变了相邻关系。63 对的中心频移差平均绝对误差分别为 0.000047 和 0.000351，按组重抽的误差降幅探索性区间为 0.000229 至 0.000397。51 个共同开隙案例中，中心绝对误差平均减少 0.000162。两法均调准 13 个，未增加达标数。

新增的四例分属四个噪声组。133 同为增加 24 点，替换五处后上下带边均下移，中心下降 0.000936。271 也增加 24 点，替换六处后第三带峰升高 0.001843，第四带谷下降 0.000062。281 同为去除四点，替换两处，总量法中心仅超差 0.000049，小于该例数值误差估计。355 从增加八点改为增加十六点，同时恢复内缩开隙。四例均不能归因于单位置替换。

两法参与了候选筛选。下一步在新组按独立于两法评分的规则选位置，同时控制面积和界面长度，检验对中心频移差的预测能否跨修改幅度保持。

[逐例](../../../runs/20261221/EXP-INV-853_202612212205/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-853_202612212205/verified.sha256)

[方案](../../../experiments/research/EXP-INV-853-方向选址与实测频移差.md) · [统计](../../../runs/20261221/EXP-INV-853_202612212205/metrics.json)
