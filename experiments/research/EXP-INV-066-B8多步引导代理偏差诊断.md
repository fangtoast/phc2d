---
title: EXP-INV-066 B8 多步引导代理偏差诊断
summary: 复用双频频谱检查代理中心偏差在划分编号后的可迁移性。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze a held-out noise split for proxy bias diagnostics.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-066 B8 多步引导代理偏差诊断

**问题：多步引导后代理带边中点的偏差能否解释确认开隙偏离目标，并在未用于校准的噪声编号上保持？** [EXP-INV-065](../../docs/results/inverse/EXP-INV-065-B8多步开隙与中心引导试点.md) 双频门未通过，0.80 确认开隙多数不覆盖目标。[冻结配置](../../configs/research/exp_inv_066_b8_proxy_bias_diagnostic.yaml)

复用 0.76 与 0.80 各 64 张晶胞和已完成密集频谱；核对掩膜哈希及求解身份后，以截断 15 的代理和同一 9×9 波矢计算带边，与物理同网格带边以及密集带边分别比较。编号 0–31 用于估计每个输入频率的代理中点偏差中位数，32–63 用于评价偏差修正前后的绝对中点误差；两个输入使用同一编号划分。报告整体、通过数值门与确认开隙子集的数量、误差、目标两侧偏移，不把闭隙中点称作带隙中心。

仅当两个目标各有至少 20 个验证编号通过数值门、修正后验证集中点平均绝对误差均较未修正降低至少 20%，且两个校准偏差同号时，支持设计一项预冻结修正的纯噪声小试。单种子开发编号划分不替代独立种子和频率留出验证；不可用当前物理标签筛选最终输出。零新增 MPB，最多 0.5 GPU 卡时及 2 分配 CPU 小时。
