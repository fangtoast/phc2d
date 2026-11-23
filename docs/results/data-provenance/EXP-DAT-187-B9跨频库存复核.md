---
title: EXP-DAT-187 B9跨频库存复核
summary: 59个不同母体的粗开隙候选中21个通过密集复核保留稳定带隙。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-187
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 59个开发候选的密集波矢与分辨率复核
dataset_scope: EXP-DAT-186中按母体去重的B9粗开隙候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-187_202611231300
---

<!--
  Dense replay of B9 coarse-open candidates across frequencies.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-187 B9跨频库存复核

从 EXP-DAT-186 的61个 B9 粗开隙候选中按母体保留59个，全部密集复核后 **21个保留稳定正带隙**。以0.01频率网格检查，其中各1个可靠覆盖0.82、0.95，另有结构覆盖0.80、0.81、0.83、0.88、0.93、0.97–0.99、1.02和1.09等网格点；相邻频率点可能由同一个晶胞覆盖，不可把各频率计数相加。[逐频率汇总](../../../runs/20261123/EXP-DAT-187_202611231300/dense_summary.json) · [已验证批次](../../../data/generated/exp_dat_187_b9_cross_frequency_verified_v1/manifest.json)

可靠覆盖0.82的结构原针对0.95生成；可靠覆盖0.95的结构原针对0.82生成。二者在各自所覆盖频率的81点粗带边也包含该频率，只是不包含各自的原目标。因此，这不改变 EXP-DAT-186 的同目标粗覆盖均为零的对照结论。[来源对照](EXP-DAT-186-B9二值投影配对对照.md)

21个晶胞与 v49 的1,800个验证、测试晶胞、另外49个已复核开发晶胞之间及本批内部均无1%周期对称近重复；与 v49 候选库没有相同掩膜或母系。[近重复检查](../../../runs/20261123/EXP-DAT-187_202611231300/b9_additions_near/summary.json) · [身份检查](../../../runs/20261123/EXP-DAT-187_202611231300/b9_additions_near/identity_summary.json)

可靠覆盖0.82和0.95的两个晶胞，在 WSL `meep_env` 的 r128 下复算已定位的两个带边波矢，2/2与 M9 一致；这不是全布里渊区重算或正式验收。[固定带边检查](../../../runs/20261123/EXP-DAT-187_202611231300/b9_additions_near/wsl_fixed_edges/results.json)

本批是在粗计算结果已知后按开隙选择，属于开发数据补充，不能用于估计前瞻选样成功率或推断物理可行域。它尚未并入 v49 的9,000结构均衡实体，形成新版本时仍需检查新版本的整体来源和跨划分关系。[实验方案](../../../experiments/research/EXP-DAT-187-B9跨频库存复核.md)
