---
title: EXP-INV-061 B8 双频代理中心方向诊断
summary: 复用三种子双频晶胞及已有频谱检查高截断代理的中心与带宽变化。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze a retrospective B8 target-frequency proxy diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-061 B8 双频代理中心方向诊断

EXP-INV-059 的前三个完整远端批次已显示双向保守区间下界不为正；其 WSL 代表复核仍在进行。为寻找目标频率引导的可检验信号，复用其 0.76 输出及 EXP-INV-058 的同编号 0.80 输出，检查高截断平面波代理能否描述真实带隙中心与带宽随输入切换的变化。这是利用已知结果的回顾性开发分析，不修改 EXP-INV-059 的结论或三种子验收。[双频规格](EXP-INV-059-B8双频配对调节复验.md) · [冻结配置](../../configs/research/exp_inv_061_b8_proxy_frequency_diagnostic.yaml)

逐个核验 384 张掩膜哈希、带对、同一 9×9 波矢、同噪声及求解身份，使用截断 15 求代理 B8 上沿和 B9 下沿。比较同网格绝对带边、中心和带宽误差；逐对比较密集 MPB 中心及带宽变化方向。两端须均通过数值门；中心变化须超过两端总不确定度之和，带宽变化须超过该和的两倍。分别保留全部逐对差值与未判定情况。

若至少 30 对中心变化可分辨且代理方向一致比例不低于 80%，仅支持设计固定几何的小规模中心梯度正反扰动物理验证；否则不使用该代理作为中心梯度依据。此门不是调频验收，也不证明局部梯度或绝对目标预测可靠。零训练、零新增 MPB，5090 最多 0.5 GPU 卡时、CPU 2 小时；身份、梯度或预算门不符时停止。