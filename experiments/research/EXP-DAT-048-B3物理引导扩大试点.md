---
title: EXP-DAT-048 B3物理引导扩大试点
summary: 用128个新起点复测物理引导补样的MPB产出。
page_type: plan
status: draft
audience: 数据与物理逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-047]
---

# EXP-DAT-048 B3物理引导扩大试点

EXP-DAT-047 的32个随机母体中，优化后有3个二值结构在81点MPB粗筛覆盖 B3–B4 / 0.46，密集复核尚在进行；同批二值平面波近似未预测到这3个命中。为估计这条补样路线的产出，沿用完全相同的平面波目标、优化步骤和二值化规则，从 EXP-DAT-043 未参与047的开发场中以新随机种子选择128个母体，四批并行生成候选。[配置](../../configs/research/exp_dat_048_b3_pwe_expansion.yaml)

先检查候选与已知开发及冻结验证、测试掩膜的周期等价，再对所有有效不同二值掩膜计算81点全BZ十带MPB。与同母体原始MPB标签逐对比较，所有粗筛覆盖0.46的晶胞再做密集复核。保留失败和数值翻转；独立随机种子不是独立拓扑的保证，此探索不使用验证与测试频谱选择候选。
