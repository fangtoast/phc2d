---
title: EXP-INV-070 B8 直接裕量成对诊断
summary: 同一批宽度引导输出上比较直接目标裕量引导与中心引导。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze direct target-margin guidance against center guidance.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-070 B8 直接裕量成对诊断

**问题：在相同开隙输出上，直接优化目标裕量能否比中心引导更可靠地改善物理裕量，并保留原确认解？** EXP-INV-069 的代理检查中，四张中心引导停滞样本有三张存在小步长代理裕量增益；其物理效果尚未验证。本诊断比较后置引导，局部扰动不计作纯噪声交付。[冻结配置](../../configs/research/exp_inv_070_b8_direct_margin.yaml) · [中心引导对照](EXP-INV-069-B8开隙后目标恢复诊断.md)

使用 EXP-INV-068 的同八张 9×9 输出，按编号与 EXP-INV-069 的中心引导输出配对。以截断 15、9×9 代理及固定偏差 0.013196736574172974，对硬目标裕量执行四次边界引导；每次最多八像素，候选未改善时逐级回退步长，且只有完整代理重算确认裕量严格增加才接受。每个母本交付最终一张，不排序；哈希相同且求解协议相同的掩膜复用既有物理频谱。

先用 RTX 5090 生成候选；EXP-INV-068 和 EXP-INV-069 均完成 M9 独立重放后，才提交本诊断新频谱。M9 最多求解八张新掩膜，最多对两张通过数值门的代表独立重放。按同编号比较直接裕量输出与中心引导输出的物理目标裕量、带宽、开闭隙和确认命中；裕量差须大于两端不确定度之和的两倍。至少四对可分辨改善，且中心引导已有确认命中均在对应输出中保留，才支持设计纯噪声双频配对试点；否则记录停滞、误差与损失。此门不替代三种子调频验收。

预留最多八组新密集频谱、两组独立重放、50 分配 CPU 小时和 0.5 GPU 卡时，无训练。CPU 求解只在 M9，本机只运行 RTX 5090 代理计算；掩膜身份失配、预计超限或求解失败时停止受影响环节。
