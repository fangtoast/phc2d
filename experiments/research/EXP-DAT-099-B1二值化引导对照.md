---
title: EXP-DAT-099 B1 二值化引导对照
summary: 在相同母体上比较二值惩罚对软结构和硬晶胞的影响。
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
related_results: [EXP-DAT-098, EXP-DAT-099]
---

# EXP-DAT-099 B1 二值化引导对照

EXP-DAT-098 的 B1 软结构代理频率显著变化，但多数晶胞二值化后与母体完全相同。本实验固定其0.29组第一个32母体分片，比较二值惩罚0.05、1、10、100；其余 PWE 优化参数一致。[配置](../../configs/research/exp_dat_099_b1_binary_penalty_diagnostic.yaml) · [问题证据](../../docs/results/data-provenance/EXP-DAT-098-B1多频率粗筛.md)

对同一母体分别生成四个硬晶胞，记录像素变化、全空气或全介质退化、PWE 软和硬带边及目标误差。对母体和全部硬晶胞按实际掩膜去重后执行81点 MPB，按相同母体配对报告开隙和0.29粗覆盖；保留所有失败。该比较用于诊断有限 PWE 引导和二值化的失配，粗采样及小规模单批对照不足以证明新的数据生成方案有效。

对照结果见 [EXP-DAT-099 结果](../../docs/results/data-provenance/EXP-DAT-099-B1二值化惩罚对照.md)。
