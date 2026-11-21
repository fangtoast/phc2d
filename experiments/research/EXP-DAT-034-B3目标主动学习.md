---
title: EXP-DAT-034 B3目标主动学习
summary: 纳入已验证母体的变形，检查0.46目标选样及留出母体预测。
page_type: plan
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-023, EXP-DAT-028, EXP-DAT-029]
---

# EXP-DAT-034 B3目标主动学习

将EXP-DAT-028的96个硬掩膜粗筛频谱加入EXP-DAT-029开发池。固定 F50:48222 的所有已知结构及变体为验证母系；其余两个0.46母系各随机取8个变体进入初始训练，其余进入候选池。原池中任何来自验证母系的结构也迁入验证组，验证组与训练及候选的母系不重叠。初始、候选、验证结构数分别为90、395、123，0.46的81点命中数分别为11、45、19。

对 B3–B4 / 0.46 比较随机、模型分歧、目标导向选样，各3个模型种子、3轮、每轮64次。使用相同的硬掩膜r64、81点标签，记录查询、目标命中与留出母系的带边误差；候选中的粗筛正例依EXP-DAT-028密集复核。初始和候选侧允许同一训练母体的不同变形，验证侧仅有一条目标母系；这是开发对照，不代表独立多母体盲测或生成器命中率。[配置](../../configs/research/exp_dat_034_b3_target_active.yaml)
