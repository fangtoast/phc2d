---
title: EXP-INV-075 B8 追加裕量引导成对诊断
summary: 在弱种子双频输出上验证追加直接裕量引导的物理效果。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-11
primary_layer: L3
---

<!--
  Freeze a paired extended-margin guidance diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-075 B8 追加裕量引导成对诊断

**问题：在调频最弱的训练种子上，对既有纯噪声输出追加直接裕量引导，能否改善真实带边裕量并保住确认解？** 以 EXP-INV-072 和 074 的 20262383 双频输出为母本，分别选自身目标确认未中且绝对裕量最接近零的三张，以及未经过高分辨率复核、确认命中且裕量最接近零的一张；共八张，选取规则和编号在配置中冻结，使各对使用相同原始求解协议。该定向局部诊断不计作新的纯噪声交付。[复核结果](../../docs/results/inverse/EXP-INV-074-B8未判定统一复核.md) · [配置](../../configs/research/exp_inv_075_b8_extended_margin.yaml)

沿用原截断 15、9×9 代理、频率偏差与每步至多八像素的严格代理增益规则，追加八步直接裕量引导，每个母本仅交付最后一张。RTX 5090 生成，复用母本及同哈希同协议频谱，新增掩膜在 M9 密集 MPB 求解。按同一频率、同一母本比较物理目标裕量和两端不确定度，须两端通过数值门且裕量增幅大于不确定度之和的两倍才计可分辨改善；至少四对改善，且两个母本确认解均保留，才支持独立噪声双频小试。两张新增代表在 M9 独立重放；未变掩膜复用频谱。局部门不替代三种子验收。

最多新增八组密集频谱、两组独立重放、50 分配 CPU 小时、0.5 GPU 卡时；不训练、不使用封存频率。CPU 求解仅在 M9；身份失配、预计超限或求解失败时停止受影响环节，记录预算及实际分配。
