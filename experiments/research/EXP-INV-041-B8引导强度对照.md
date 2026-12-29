---
title: EXP-INV-041 B8 引导强度对照
summary: 在固定噪声与轨迹窗口下比较更强的带边代理引导和已有弱引导。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze a paired B8 guidance-strength pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-041 B8 引导强度对照

对 EXP-INV-040 已冻结的同一训练检查点、64 个噪声编号和随机后验流，将带边代理引导的每步最大像素变化从 0.04 提至 0.20，其余参数不变。每个编号只交付一张纯噪声生成的硬掩膜，与无引导和弱引导的同编号晶胞配对；按相同掩膜和求解协议复用频谱。[配置](../../configs/research/exp_inv_041_b8_guidance_strength.yaml) · [弱引导协议](EXP-INV-040-B8带边代理引导小试.md)

发起依据为弱引导在 64 张中只改变 14 张、每张 1–3 像素，M9 全批 0 张确认命中；两侧带边共有 5 个超出配对不确定度的变化，均与代理方向一致。#23 的 B9 下沿可分辨地上移但仍未覆盖 0.80，WSL 独立复核正在运行。这些结果不保证更强引导有效；本小试比较确认命中、闭隙、未判定、逐编号带边及几何变化。任何新掩膜均按原密集 MPB 口径判定。已返回结果尚无确认解时，选择其中最接近目标的开隙样本 #23 并行进行 WSL 独立复核；若剩余候选出现确认解，再优先复核该解。三个训练种子的独立新噪声稳定交付、0.76↔0.80 与 B2/B3 原调频门不变。

采样上限 2 GPU 卡时。最多 64 张新增密集频谱，预计 71.3 分配 CPU 小时；M9 与 WSL 合计硬上限 106 分配 CPU 小时，含 WSL 预留 4 小时。哈希失配、零引导复现失败、数值错误或预计超限时停止受影响环节。若无确认解，结束本强度小试并分析失效；有确认解才冻结方法并推进独立复验。
