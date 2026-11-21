---
title: EXP-DAT-075 复用全带边监督主动选样
summary: 利用已经计算的另一组候选的带边标签，检验稀缺带对主动选样的改善。
page_type: plan
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-067, EXP-DAT-071]
---

# EXP-DAT-075 复用全带边监督主动选样

EXP-DAT-067 的1024个开发候选均已有九带对81点 MPB 带边。EXP-DAT-071 对 B5、B6 各使用512个候选；本实验对每个带对额外使用另512个候选的已有带边作为初始训练标签，原512个的训练、验证及候选划分保持不变，且检查母系不跨划分。[配置](../../configs/research/exp_dat_075_cross_band_coarse_supervision.yaml) · [九带对粗标签统计](../../runs/20261121/EXP-DAT-067_202611212120/coarse_supervision_summary.json)

沿用 EXP-DAT-071 的 ConvNeXt、三个种子、三轮各64次候选查询和目标选样规则，比较相同验证集上的排序、阈值检出以及候选查询命中。新增512个训练标签已在先前计算中取得，无需新增求解，但其历史获取成本应保留，不能声称总标签预算与基线相同。每个带对的验证样本固定为64个开发母体，因此结果属于回放，须以独立母体和前瞻 MPB 复核检验。
