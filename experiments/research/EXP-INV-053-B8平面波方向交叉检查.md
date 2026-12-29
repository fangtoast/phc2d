---
title: EXP-INV-053 B8 平面波方向交叉检查
summary: 使用已有四母系与七母系同噪声输出检查平面波近似的带边变化方向。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze a B8 paired physics-proxy direction check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-053 B8 平面波方向交叉检查

复用 EXP-INV-052 的 64 对同噪声掩膜和既有密集 MPB，检查 EXP-INV-050 有限截断平面波近似的变化方向能否跨一组新的配对保持。固定 9×9 相同波矢、截断 3 和 5；逐掩膜核验哈希、数值门与求解协议。单带边变化仅在超过两端总不确定度之和时比较符号，带宽变化使用其两倍作为保守可分辨门。绝对误差另列，近似不作为最终验收。[上轮基线](../../docs/results/inverse/EXP-INV-050-B8平面波代理核验.md) · [掩膜来源](../../docs/results/inverse/EXP-INV-052-B8母系多样性配对.md) · [冻结配置](../../configs/research/exp_inv_053_b8_pwe_crosscheck.yaml)

本轮无新增 MPB、无训练，5090 最多 0.25 GPU 卡时，CPU 最多 2 小时。若身份不符、梯度非有限或投影超预算则停止。结果仅为开发数据上的方向检查，不能声称独立调频成功；下一阶段仍需新噪声下逐批 64 张原始输出与密集 MPB 验收。