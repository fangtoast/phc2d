---
title: EXP-DAT-089 B6 频率条件选样回放
summary: 复用完整粗带边检验频率变化对主动选样的影响。
page_type: plan
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-075, EXP-DAT-076, EXP-DAT-085, EXP-DAT-086, EXP-DAT-089]
---

# EXP-DAT-089 B6 频率条件选样回放

当前前瞻对照只训练开隙分类器，不能判断模型是否能根据频率挑选晶胞。本实验复用已有81点 MPB 九带对上下边，训练同一带边预测架构，分别输入 B6 的0.65或0.67作为选样目标；比较模型选样与同预算随机选样，并测量两种目标的交叉覆盖和第一轮选样变化。[配置](../../configs/research/exp_dat_089_b6_frequency_acquisition_replay.yaml)

合并 EXP-DAT-075 的1024个开发候选及 EXP-DAT-076、085、086 已完成粗算的不同母系候选。全来源检查几何键与母系后，以固定种子按母系划分初始训练、未查询候选池和验证集；不同频率、策略和三个种子共用该划分。部分历史候选经过模型选样，标签分布存在偏置；不引入冻结盲测样本。

每组执行三轮各64次查询回放，模型每轮仅使用初始标签和先前查询标签。第一轮不同频率组使用同种子与相同初始训练集，保存预测、选样和全部带边以检查频率切换；后续轮因所查询标签不同可产生不同模型。分别报告本目标及交叉目标的粗覆盖、重叠、验证带边误差和计算成本，并与随机组比较；零或稀少正例时保留不利结果。该实验为已有粗标签回放，不证明密集 MPB 命中率、生成器频率条件能力或连续频率泛化。

三种子逐轮和频率切换结果见 [B6频率条件选样回放](../../docs/results/data-provenance/EXP-DAT-089-B6频率条件选样回放.md)。
