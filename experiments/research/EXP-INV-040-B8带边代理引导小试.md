---
title: EXP-INV-040 B8 带边代理引导小试
summary: 对纯噪声采样加入冻结正向代理的带边方向引导，与原输出逐编号配对。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze a paired B8 surrogate-guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-040 B8 带边代理引导小试

对 20262381 的旧检查点，用 EXP-INV-037 的 20264211 噪声和后验流生成 64 张，复用原版同编号密集 MPB。每条轨迹在 `t=148` 至 `20` 间每四步对预测干净晶胞做一次冻结代理的目标裕量梯度更新，每步最大像素变动 0.04。只交付每个噪声编号的一张原始生成结果，不按代理结果挑选。[配置](../../configs/research/exp_inv_040_b8_surrogate_guidance.yaml) · [原噪声结果](../../docs/results/inverse/EXP-INV-037-B8同噪声权重对照.md#三组独立新噪声)

方向选择依据为两个母本的四个已计算扰动上，代理预测的上下带边变化方向与 MPB 相同；在 256 张已有晶胞上，该代理漏判三个确认解，不能用其绝对值作物理验收。这些是探索性诊断，不能证明新轨迹有效。先以零引导逐值复现原连续输出及硬掩膜；对正式引导记录改动像素与随机流、掩膜哈希、逐编号双带边、确认命中、未中与未判定。按照 EXP-INV-037 相同密集协议回放。在新频谱返回前，以基线最接近目标且本次掩膜发生变化的编号 23 作为 WSL 独立复核代表；若其他编号出现确认解，再检查是否需要补充复核。无确认解则记录失效类型并结束小试；有确认解才冻结方法，以新噪声和三个训练种子复验，再检查 0.76↔0.80 与 B2/B3 原调频门。

最多 64 张新增密集频谱，预计 71.3 分配 CPU 小时；M9 与 WSL 合计硬上限 106 分配 CPU 小时，含 WSL 预留 4 小时。采样和对照上限 2 GPU 卡时。哈希失配、复现失败、数值错误或预计超限时停止受影响环节。
