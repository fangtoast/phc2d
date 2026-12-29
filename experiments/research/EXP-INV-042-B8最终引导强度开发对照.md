---
title: EXP-INV-042 B8 最终引导强度开发对照
summary: 在已使用的开发噪声上测试最后一档更强引导，成功后转入独立三种子复验。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the final development-batch guidance-strength pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-042 B8 最终引导强度开发对照

在 EXP-INV-041 的同一检查点、64 个噪声编号和随机后验流下，将带边代理引导的每步最大像素变化从 0.20 提至 0.80，其余参数保持不变。每条纯噪声轨迹只交付一张原始硬掩膜；相同掩膜和协议的频谱按哈希复用。零引导须逐值重放存档，新增掩膜使用相同密集 MPB 及 WSL 独立复核。[配置](../../configs/research/exp_inv_042_b8_guidance_final_strength.yaml) · [上一档规格](EXP-INV-041-B8引导强度对照.md)

已完成的 M9 全批中，两档引导均为 0/64 确认覆盖。#23 的 B9 下沿从无引导的 0.798292 上移至 0.798946、0.799290，均未覆盖 0.80；每档也会移动 B8 上沿。EXP-INV-041 的 WSL 独立复核尚在运行。这里固定最后一档强度，是开发对照而非独立成功率估计；同一噪声批已用于方法选择。若仍无确认解，停止该强度递增路线，转向可训练条件、数据及生成机制的诊断。若有确认解，先完成独立 WSL 复核，再冻结方法并用三个训练种子的全新噪声各 64 张验收，随后执行 0.76↔0.80 和 B2/B3 原调频门。

最多 64 张新增密集频谱，预计 71.3 分配 CPU 小时；M9 与 WSL 合计硬上限 106 分配 CPU 小时，含 WSL 预留 4 小时。采样和对照上限 2 GPU 卡时。掩膜身份、零引导重放或数值协议失配时停止受影响环节。
