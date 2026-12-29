---
title: EXP-INV-074 B8 未判定统一复核
summary: 对三种子所有涉及未判定评分的掩膜统一追加高分辨率复核。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-11
primary_layer: L3
---

<!--
  Freeze the full unresolved-mask resolution follow-up.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-074 B8 未判定统一复核

**问题：统一提高数值分辨率后，EXP-INV-072 的未判定样本会如何影响三种子双向调频的保守区间？** 固定原始 384 张输出和配对关系，选择任一目标评分为未判定的全部掩膜，以哈希和协议去重；三种子分别 20、14、22 张，共 56 张，其中四张复用 EXP-INV-073 同协议结果，最多新算 52 张。选样不按裕量方向或命中潜力过滤。[原复验](../../docs/results/inverse/EXP-INV-072-B8直接裕量三种子双频复验.md) · [四例诊断](../../docs/results/inverse/EXP-INV-073-B8未收敛分辨率诊断.md)

使用 EXP-INV-073 的 M9 密集 MPB 协议：基准 192、带边 224/256、网格 9/17/25/33、容差 0.0005。每张新频谱对 0.76 和 0.80 同时评分。对选中掩膜以新协议统一替换两个目标的评分，其余保留原已确认结果，使用原配对和保守 95% 区间计算函数；仍未通过数值门或裕量不超过不确定度者保留未判定。原 EXP-INV-072 结果不可改写；此项为事后补证，不作为独立新噪声复验。若结果支持方法，再按冻结规则用新噪声做三种子独立复验，并检验 B2/B3。

预算上限 52 组新增频谱、300 分配 CPU 小时、零 GPU；不重新训练。M9 并行分片每片最多 8 张、请求 8 CPU、32 GB、180 分钟，实际分配最多 13 CPU；提交前核查总预留不超过上限。掩膜、协议、资源预留或求解失败时停止受影响环节。仅 M9 执行 CPU/MPB。逐例记录带边、误差、状态、身份及费用，并报告覆盖性和结果。
