---
title: EXP-DAT-062 扩充标签后主动选样
summary: 使用新增B3开发标签重训分类器并在新母体上前瞻对照。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-054, EXP-DAT-057, EXP-DAT-058]
---

# EXP-DAT-062 扩充标签后主动选样

EXP-DAT-057 中旧分类器的可靠命中低于随机。采用 EXP-DAT-055 的512个 B3 / 0.46 已标记开发后代，按固定种子及母系划为448个初始训练、32个开发验证、32个未用候选；三个独立种子各训练一个三成员分类器，固定取每个运行的第一成员。沿用原网络，正例损失权重由10调整为2，以检验此前出现的全正或全负问题能否缓解；记录未校准分数和留出母系的检出、误报。[配置](../../configs/research/exp_dat_062_retrained_active_pilot.yaml)

从 EXP-DAT-058 的开发母体排除 EXP-DAT-060 已用母体，剩余256个按固定 B3 / 0.46 PWE 参数生成二值后代，并与冻结评估池和批内结构进行近重复筛查。新后代任何 MPB 标签产生前，用上述三个固定检查点冻结每组64次随机查询和目标查询；目标组继续使用概率、分歧和随机探索。统一求解候选池的81点 MPB，对两组选中的粗覆盖晶胞进行密集复核，比较每组可靠命中。查询池为新母体但同类随机场，测试组不参与训练和策略选择；单次试点不能证明跨几何族或连续频率泛化。
