---
title: EXP-DAT-162 混合集v44审计
summary: 新增B3开发与冻结评估复核结构，候选库9815个并重建9000晶胞均衡实体。
page_type: evidence
status: draft
audience: 数据集负责人与条件生成研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-162
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 混合候选库逐晶胞与划分审计、九带对频率预留及跨划分近重复检查
dataset_scope: 7610个开发晶胞及2205个冻结评估晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420/remote_v44
---

<!--
  Mixed dataset v44 candidate audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-162 混合集v44审计

混合候选库 v44 包含 **9,815个不同晶胞**，较 v43 增加36个 B3 稳定开隙结构：开发侧18个、冻结评估侧18个。逐掩膜与带对标签审计完成，329条附加带对频谱通过校验，归一化母系无跨划分冲突。[候选库审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/audit_v44.json) · [新增冻结样本](EXP-DAT-175-B3高频冻结粗筛.md)

M9 已重建 **9,000晶胞**频率预留实体，九带对各分配开发800、验证100、测试100个；此前预留保持满足，并新增 B3 / 0.57 验证1个、测试2个，以及 B3 / 0.59 验证1个。B3 / 0.59 测试侧仍无可靠覆盖。实体通过掩膜、带对、谱系及1万次连续条件抽样检查；以周期对称下1%像素差异为阈值，未发现跨划分近重复。[分配审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/balanced_v44_frequency_audit.json) · [频率分配](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/balanced_v44_frequency_allocation.json) · [跨划分检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/release_frequency_cross_split_near_audit.json)

完整 HDF5 位于 M9，本地保存了哈希核验后的结构索引、带隙区间和频率覆盖表；本地空间不足以安全保留第三份完整实体。[数据位置](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/location.json) · [结构索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/catalog/structure_index.csv) · [频率表](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/catalog/frequency_coverage.csv)

v44 的10,144条带对复核记录均已逐条核验掩膜、求解设置、数值门与带边，未发现不一致。4个新增 B3 频率预留评估晶胞在 WSL `meep_env` 逐个重算两个已定位带边波矢，r128 下4/4与 M9 相差不超过0.0005；这是固定点检查，不是完整布里渊区重算。频率分布仍不均衡，正式物理验收与生成器筛选前命中率仍需验证。[求解身份检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/refinement_identity_summary.json) · [WSL固定点检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v44/wsl_frequency_fixed_edges/results.json) · [v43结果](EXP-DAT-162-混合集v43审计.md)
