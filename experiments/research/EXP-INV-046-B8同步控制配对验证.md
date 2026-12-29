---
title: EXP-INV-046 B8 同步控制配对验证
summary: 在历史控制重训无法逐值重放后，用同环境同步训练的两组执行固定噪声物理对照。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the matched B8 replay-control comparison before sampling.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-046 B8 同步控制配对验证

EXP-INV-045 原训练计划重放的 4500 步参数与历史检查点不逐值一致，因此不将历史控制批的频谱直接作为其配对控制。改用本次同环境、同初始检查点和同训练随机种子下训练的控制组与子代组：除预先指定的 1024 个 B8 子代抽样位置外，训练计划与验证条件一致；两组均训练 5000 步，固定读出 4500 步。[原试点](EXP-INV-045-B8子代配对续训试点.md) · [固定检查点与预算](../../configs/research/exp_inv_046_b8_matched_replay_comparison.yaml)

两个检查点分别在 B8–B9 / 0.80 由 64 个纯噪声编号生成原始掩膜；固定 EXP-INV-034 的初始噪声、批大小和后验随机流，验证两组初始噪声与随机流终态逐值一致。该批用于开发决策，不作独立成功率估计。按掩膜哈希和求解协议复用已有频谱，其他候选进行 M9 密集 MPB；两组各选一个代表在 WSL Ubuntu `meep_env` 独立复核。逐组与逐编号报告确认命中、确认未中、未判定、开闭隙、去重和带边裕量。

子代组至少出现一张确认解且独立复核一致时，冻结方法，进入三个训练种子各 64 张独立新噪声复验，再执行 0.76↔0.80 和 B2/B3 既定调频门。若未确认解，记录对应闭隙、偏移和未判定数量，结束本对照。保持原母系划分及所有封存频率窗口；母系选择利用了 0.80 开发目标。

至多新增 128 张密集频谱，M9 与 WSL 合计预留最多 211 分配 CPU 小时，其中两组独立复核预留 8 小时；本次采样预留 0.25 GPU 卡时，EXP-INV-045 已发生的训练用量另列。身份、随机流、划分或求解协议不一致时停止受影响环节。
