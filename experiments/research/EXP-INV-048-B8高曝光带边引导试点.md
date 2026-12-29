---
title: EXP-INV-048 B8 高曝光带边引导试点
summary: 配对检验已冻结的带边代理引导能否改善高曝光模型的纯噪声交付。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the combined exposure and bounded guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-048 B8 高曝光带边引导试点

**问题：在高曝光检查点上加入既有温和带边代理引导，能否让纯噪声批确认覆盖 0.80？** 高曝光对照中 5 张从确认闭隙变为确认开隙，但 64 张均未确认覆盖；旧权重上 0.20 引导曾推动 #23 的 B9 下沿接近目标，却没有产生确认解。代理在生成分布的绝对误差较大，不能作为覆盖判定。[高曝光结果](../../docs/results/inverse/EXP-INV-047-B8子代曝光量对照.md) · [旧权重引导结果](../../docs/results/inverse/EXP-INV-041-B8引导强度对照.md) · [代理误差](../../docs/results/inverse/EXP-INV-042-B8最终引导强度对照.md)

固定 EXP-INV-047 的 20262381 第 4500 步检查点、64 个初始噪声和后验随机流。冻结既有 K5 代理及 EXP-INV-041 的引导参数：最大单像素步长 0.20、时间步 148 至 20、每 4 步施加一次；不新增强度搜索。先以零引导逐值重放 EXP-INV-047 的高曝光输出，再从相同噪声生成 64 张引导输出。逐编号比较与物理验收仅使用原始二值掩膜，按哈希及相同求解协议复用既有频谱；其余掩膜使用 M9 密集 MPB，并在 WSL Ubuntu `meep_env` 独立复核代表样本。逐组报告确认命中、确认未中、未判定、开闭隙、去重与带边裕量。[冻结配置](../../configs/research/exp_inv_048_b8_exposure_guidance.yaml)

若单种子至少一张确认解且 WSL 复核一致，冻结组合方法并进入三种子独立噪声各 64 张复验，之后验证 0.76↔0.80 及 B2/B3 双向调频原门；否则记录失败模式并结束该组合试点。本批噪声参与开发，不用于独立成功率估计。最多新增 64 张密集频谱，预留 106 分配 CPU 小时（含 WSL 4 小时）和 2 GPU 卡时；检查点、随机流、掩膜身份或求解协议失配时停止相关环节。
