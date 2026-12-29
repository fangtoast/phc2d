---
title: EXP-INV-050 B8 平面波代理核验
summary: 用已有 MPB 网格与配对扰动核验可微 TE 平面波近似的误差和局部方向。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the B8 differentiable PWE preflight.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-050 B8 平面波代理核验

高曝光与神经带边代理引导组合仍无确认解。**检查已有可微 TE 平面波近似能否在生成分布上合理反映 B8/B9 带边及局部变化方向**，作为是否尝试不同物理引导机制的前置证据。

复用 EXP-INV-047 的 64 张无引导输出和 EXP-INV-048 的同噪声引导输出，以及各自已有 9×9 MPB 网格与密集带边。固定 PWE 截断为 3、5，使用与 MPB 相同的 9×9 波矢；逐样本报告 B8 上沿和 B9 下沿相对同网格 MPB 的误差，逐配对报告 PWE 与 MPB 在物理变化超过两次密算总不确定度之和时的方向一致数。先以固定编号 0、4、23、52 测量预测与梯度计算耗时及有限性，若外推超预算或梯度非有限，停止对应截断。数值门及最终覆盖仍只能由密集 MPB 给出；本轮结果仅是回顾性代理验证，不宣称泛化或目标交付。[配置](../../configs/research/exp_inv_050_b8_pwe_audit.yaml) · [原配对证据](../../docs/results/inverse/EXP-INV-048-B8高曝光带边引导.md)

零新增 MPB、无训练；上限 0.25 GPU 卡时和 2 分配 CPU 小时。掩膜、波矢或频谱身份不一致时停止该环节。
