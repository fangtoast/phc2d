---
title: EXP-INV-573 互补分组隔离同相接触
summary: 四邻接触较多时，去料主要压低第四带，增料主要抬高第三带
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-573
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 互补分组隔离同相接触
dataset_scope: 569 的 73 个困难起点，固定原样补峰和原谷，等暴露互补分组
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-573_202612202209
---

# 互补分组隔离同相接触

相同的 16 个位置拆成互补两半，每半与固定的 8 个反向位置一起修改。两种拆法逐像素总暴露相同，对角和轴向二格邻接总数也相同。下表为高接触减低接触的两半平均频移，单位为归一化频率百万分之一。

| 改变分组的一侧 | 第三带 | 第四带及 98.75% 区间 | 宽度及 98.75% 区间 |
|---|---:|---:|---:|
| 增料 | +78.1 | +3.0（−12.1 至 16.2） | −75.1（−140.8 至 −14.2） |
| 去料 | −5.3 | −191.2（−293.7 至 −97.3） | −185.9（−286.9 至 −94.1） |

去料侧 50/73 个起点第四带下降，49/73 个宽度下降。增料侧 42/73 个宽度下降，第四带未通过方向判据。仅保留接触数能拉开的起点时，增料 71 例和去料 72 例的平均宽度差分别为 −77.2、−188.5。按每例接触差归一后再平均为 −6.7、−26.3。

结果支持分别研究增料与去料的带边响应。固定点下，任意单像素贡献相加都无法解释互补两半的差别。分组还会改变更远距离的共现关系和多点相互作用，尚不能将差值全归因于四邻接触。下一步在新起点检验这种分带差异能否指导等面积选址，并以全区带宽评价。

[逐例](../../../runs/20261220/EXP-INV-573_202612202209/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-573_202612202209/verified.sha256)

[方案](../../../experiments/research/EXP-INV-573-互补分组隔离同相接触.md) · [统计](../../../runs/20261220/EXP-INV-573_202612202209/metrics.json)
