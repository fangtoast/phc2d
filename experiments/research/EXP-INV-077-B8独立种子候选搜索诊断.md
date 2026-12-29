---
title: EXP-INV-077 B8 独立种子候选搜索诊断
summary: 在未参与选例的训练种子上检验单像素搜索的物理效果。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-11
primary_layer: L3
---

<!--
  Freeze the independent-seed ranked-flip diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-077 B8 独立种子候选搜索诊断

**问题：在未参与候选搜索选例的训练种子上，检查多个单像素候选能否可靠改善真实裕量？** 使用 EXP-INV-072 的 20262382 双频原始输出，在每个频率选三张原协议确认未中、绝对裕量最接近零的晶胞，以及一张未经高分辨率复核、确认命中且裕量最接近零的晶胞；八个编号预先冻结。母本均使用原求解协议。[配置](../../configs/research/exp_inv_077_b8_ranked_flip_independent.yaml) · [前序诊断](../../docs/results/inverse/EXP-INV-076-B8停滞晶胞单像素诊断.md)

每张母本使用截断 15、9×9 代理和原固定频率偏差，按正梯度排序的前八个边界像素逐个翻转并重新计算代理裕量，选代理增益最大的正增益单像素；不存在正增益则原样输出。每母本只交付一张，复用同哈希同协议频谱，其余在 M9 密集 MPB 求解。按同编号比较物理裕量；改善需两端通过数值门且增幅超过两端不确定度之和的两倍。至少四对改善且两张母本确认解均保留，才支持进一步制定纯噪声采样小试；否则保留结果并继续诊断。最多两张新增收敛代表在 M9 独立重放。此局部开发试验不替代独立新噪声及三种子验收。

最多八组新增密集频谱、两组重放、50 分配 CPU 小时和 0.5 GPU 卡时；RTX 5090 代理计算，MPB 只在 M9。不训练，不使用封存频率；掩膜身份失配、预计超限或求解失败时停止受影响环节。
