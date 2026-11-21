---
title: EXP-DAT-090 B6 频率条件前瞻对照
summary: 对全新候选比较同一带边模型的两个目标频率选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-089, EXP-DAT-090]
---

# EXP-DAT-090 B6 频率条件前瞻对照

EXP-DAT-089 的已有标签回放显示频率切换会改变选样，但第一轮命中不稳定。本实验固定其中首个登记种子20261311的第一轮三个带边预测器，不按回放表现挑选检查点；在新的未标记候选上比较 B6 / 0.65、B6 / 0.67 和随机选样。[配置](../../configs/research/exp_dat_090_b6_frequency_prospective.yaml) · [回放结果](../../docs/results/data-provenance/EXP-DAT-089-B6频率条件选样回放.md)

用独立种子生成512个开发母体，先与既有开发和冻结评估参考筛重；其中前后各256个以固定 PWE 参数分别引导至0.65、0.67，合并后再次筛重。对通过筛查的所有候选用同一模型集合预测一次九带对带边；两种目标频率各按固定规则选64个，共用一个64个的随机基线。保存各组、交集、模型与候选哈希，任何本批 MPB 标签产生前冻结全部选样。

对三组候选并集执行81点 MPB，分别报告各组两种频率交叉覆盖、开隙数、重叠与计算成本；对任一目标粗覆盖的并集做密集全 BZ 和分辨率复核，报告可靠覆盖。未粗覆盖者未密集复核，不据此断言物理不可行。候选来自两种固定物理引导分布，比较仅针对该池；本实验检验主动选样而非生成器筛选前命中率。

前瞻粗算、密集复核和带边误差诊断见 [B6频率前瞻结果](../../docs/results/data-provenance/EXP-DAT-090-B6频率前瞻粗筛.md)。
