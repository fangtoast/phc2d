---
title: EXP-INV-055 B8 高截断剩余配对检查
summary: 检查截断 15 在前期试点未选中的 56 对晶胞上的带边与带宽方向。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the remaining-pair B8 plane-wave check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-055 B8 高截断剩余配对检查

EXP-INV-054 中较高截断降低了选定 8 对的绝对带边误差，但仍有带宽方向反例。复用 EXP-INV-052 的其余全部 56 对，按固定编号核验掩膜和同网格物理频谱，检验截断 15 的误差和方向；分别报告这 56 对、此前 8 对及合计 64 对。所有掩膜和频谱均为已用于开发的历史样本，不是独立生成批次。[试点](../../docs/results/inverse/EXP-INV-054-B8平面波截断收敛.md) · [冻结配置](../../configs/research/exp_inv_055_b8_pwe_remaining_pairs.yaml)

同网格绝对误差比较 9×9 MPB；方向比较已完成的密集带边，只计两端数值门通过且单边变化超过两端不确定度之和、带宽变化超过该和两倍的配对。复用 EXP-INV-053 的截断 5 预测和 EXP-INV-054 的截断 15 预测。先检查有限梯度、单样本耗时与资源投影；异常或预计超限时停止。

RTX 5090 最多 0.5 GPU 卡时，CPU 最多 2 小时；零新增 MPB、零训练。结果用于决定物理信号是否值得开展小规模扰动验证，不构成生成、频率控制或物理交付的验收。