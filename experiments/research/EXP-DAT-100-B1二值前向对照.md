---
title: EXP-DAT-100 B1 二值前向对照
summary: 在相同母体上比较软前向与二值前向的物理效果。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-098, EXP-DAT-099, EXP-DAT-100]
---

# EXP-DAT-100 B1 二值前向对照

EXP-DAT-099 中单独提高二值惩罚没有改善 B1 的 MPB 粗开隙或0.29覆盖。本实验在同一32个母体上，以二值晶胞计算 PWE 前向值、使用直通估计传递近似梯度，分别测试二值惩罚0.05和100；与 EXP-DAT-099 的软前向同参数组及母体配对比较。[配置](../../configs/research/exp_dat_100_b1_straight_through_diagnostic.yaml) · [已有对照](../../docs/results/data-provenance/EXP-DAT-099-B1二值化惩罚对照.md)

记录硬掩膜变化、退化、PWE 硬带边与目标误差。将新硬晶胞与 EXP-DAT-099 已求解掩膜按实际像素去重，对尚未求解的不同掩膜执行相同81点 MPB；按母体配对报告开隙数和目标覆盖，保留失败。直通梯度是近似估计，不是硬阈值的真实导数；单批粗算只用于判断后续方案，不代表生成器命中率或最终密集物理验收。

对照结果见 [EXP-DAT-100 结果](../../docs/results/data-provenance/EXP-DAT-100-B1二值前向对照.md)。
