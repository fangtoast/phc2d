---
title: EXP-INV-034 前十条 TE 能带交付测试
summary: 用 27 个请求和三个冻结训练种子验证周期 U-Net 的固定预算交付能力。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-04
primary_layer: L3
---

<!--
  Define the fixed-budget inverse-design delivery study across nine adjacent TE band pairs.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-034 前十条 TE 能带交付测试

对每个带对提出两个指定工作频率任务和一个仅开隙任务。每个任务使用三个训练种子，每个种子给出 64 个由纯噪声生成的候选，共 81 批、5,184 个候选实例。交付成功指一批至少有一个 MPB 确认解。[冻结配置](../../configs/research/exp_inv_034_v51_ten_te_bands.yaml)

指定频率使用 EXP-INV-032 的零母系增量周期 U-Net。仅开隙使用 EXP-INV-027 的仅带对周期 U-Net。v51 的开发、验证和测试划分为 7,200、900、900。沿用对应历史采样种子、300 步余弦调度、原随机后验和零阈值。两个频率共享同一随机流。八个预留频率保持封存。B9–B10 / 0.85 为探索性请求，开发集 62 个支持母系，验证集 1 个。旧频率模型、DiT、cVAE 和检索加变形用作有同任务证据处的历史参照。[基线协议](EXP-INV-027-v51基线诊断.md) · [频率模型选择](EXP-INV-033-B4母系数量与抽样份额.md)

用原有 r64、81 点 TE 谱粗筛，随后按掩膜、带对和求解设置去重并用同一密集流程复核。令下带最高点、上带最低点分别为 \(L,U\)，误差和为 \(u\)。通过数值门后，目标频率的最近带边裕量大于 \(u\) 时确认为命中，小于 \(-u\) 时确认为不命中。仅开隙任务以 \(U-L>2u\) 确认开隙、\(U-L<-2u\) 确认闭合。逐例记录阈值附近、未收敛和缺失求解，两个频率用相同带边交叉评分。仅开隙任务分别报告中心频率与逐批最大相对带宽。

先核对六份权重及历史密集结果。首种子完成后依据九个带对的分配 CPU 小时重算余下两种子的预算。M9 总上限 4,200 分配 CPU 小时，本机上限 2 GPU 卡时，均包含重试。估计超限时保留完成结果及待办清单。正式流程验收和独立物理抽查使用 WSL Ubuntu 的 `meep_env` 并分别登记。验收要求逐候选追溯至任务、权重、种子、掩膜和评价状态，每批三种状态总计 64。图册按候选编号再按训练种子选取可用案例，包括成功、闭合、未判定和目标落在开隙两侧的案例。
