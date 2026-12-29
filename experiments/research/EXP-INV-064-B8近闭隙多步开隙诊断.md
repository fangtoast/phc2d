---
title: EXP-INV-064 B8 近闭隙多步开隙诊断
summary: 用八个确认闭隙母本检验重复边界宽度引导的物理效果。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze a bounded repeated-width diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-064 B8 近闭隙多步开隙诊断

**问题：对纯噪声生成后确认闭隙的晶胞，多次边界宽度引导能否在数值不确定度之外增宽或开隙？** EXP-INV-063 的 0.80 批次远端结果中 53/64 张确认闭隙；该批两项独立复核仍在进行。此处仅使用已完成密集求解的晶胞和频谱作为局部开发诊断，不将扰动计为纯噪声命中。[冻结配置](../../configs/research/exp_inv_064_b8_iterated_width_diagnostic.yaml)

从该批确认闭隙且数值门通过的晶胞中按真实带边宽度从大到小选前八张，编号已冻结。复用母本密集频谱，以截断 15、9×9 波矢代理逐次执行最多三个宽度引导步骤，每步最多改变八个周期边界像素，且代理完整重算宽度必须增加；相同掩膜或已有协议频谱按哈希去重。每母本只交付一张最终扰动，无候选排序。

最多八张新掩膜用既有密集 TE 协议求解，选至少一张通过数值门的结果在 WSL Ubuntu `meep_env` 独立复核。逐张比较物理宽度、开闭隙、0.80 裕量和不确定度；宽度改善须大于两次总不确定度之和的两倍。至少四张改善且至少一张确认开隙，才支持设计重复开隙引导的纯噪声配对试点。否则保留失败与未判定，改查开隙约束。预留最多 8 组密集频谱、20 分配 CPU 小时及 0.25 GPU 卡时，无训练。
