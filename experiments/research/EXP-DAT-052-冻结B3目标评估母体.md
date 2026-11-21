---
title: EXP-DAT-052 冻结B3目标评估母体
summary: 对求解前锁定的验证与测试母体生成频率覆盖候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-042, EXP-DAT-047, EXP-DAT-048, EXP-DAT-049]
---

# EXP-DAT-052 冻结B3目标评估母体

在任何本批物理求解前，用独立种子生成验证与测试各256个周期场母体，排除已知参考和各母体间周期等价，锁定掩膜、谱系及划分。每个划分按冻结顺序各128个分别指定0.46和0.49，使用 EXP-DAT-047 的固定PWE引导参数生成二值后代；不读取母体或后代MPB标签来调整引导参数。生成步骤保留原母系和划分，并对后代与已知开发、其他冻结母体及后代做40像素周期对齐近重复筛查；与自身母体的匹配允许，其余匹配均隔离。[配置](../../configs/research/exp_dat_052_frozen_b3_guidance.yaml)

在几何筛查完成且后代清单冻结后，统一计算剩余二值后代的81点全BZ十带MPB。各划分、各指定频率按冻结顺序最多取12个粗覆盖候选进行密集复核；每个结构只贡献一个母系，未覆盖、近重复或物理复核失败均保留，缺额不能复制凑数。最终比较每个划分和频率的可靠覆盖数、母系数及稀缺带对配额。新的测试母系不参与模型训练、选参或策略选择；此批仅构建评估数据，不是生成器成绩。
