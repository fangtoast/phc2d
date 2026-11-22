---
title: EXP-DAT-162 混合集v48审计
summary: 9915个候选晶胞形成九带对均衡实体，保留既有稀缺频率并增加B7开发及B3测试样本。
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
evidence_scope: 均衡实体频率分配、跨划分近重复和带对求解身份审计
dataset_scope: 9000个均衡晶胞及9915个候选晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420/remote_v48
---

<!--
  Balanced dataset v48 audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-162 混合集v48审计

由 **9,915个不同候选晶胞**分配的 v48 均衡实体包含9,000个晶胞，九个带对各有开发800、验证100、测试100个。开发集中 B7 / 0.59 可靠覆盖49个不同谱系，B9 / 0.95 预留8个；B3 / 0.59 的开发、验证和测试分别有5、1、1个。[候选库](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v46/audit_v46.json) · [实体审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/balanced_v48_frequency_audit.json) · [频率统计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/catalog/frequency_coverage.csv)

v48 通过替换已有分配中的部分晶胞引入新样本。相对 v45，在0.01频率网格、各划分的主带对分配中，原有非零频率点没有消失，原有数量不超过5的频率点也没有减少；这不代表频率连续覆盖或更常见频率数量不变。[频率对照](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/frequency_coverage_comparison.json) · [替换检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/rare_coverage_swap_audit.json) · [v45审计](EXP-DAT-162-混合集v45审计.md)

在1%周期对称像素差阈值下，全部1,800个验证与测试晶胞未发现跨划分近重复；候选库10,244条带对记录通过掩膜、计算设置和带边身份检查，实体9,328条带对标签均可追溯至对应求解文件。[跨划分检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/release_frequency_cross_split_near_audit.json) · [求解身份审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v46/refinement_identity_summary.json) · [实体求解索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/release_frequency_solver_trace.json)

抽查2个 B7 开发晶胞和1个 B3 测试晶胞，在 WSL `meep_env` 的 r128 下重算已定位的两个带边波矢，3/3与 M9 相差不超过0.0005；这不是全布里渊区重算。[固定带边检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/wsl_frequency_fixed_edges/results.json)

完整 HDF5 保存在 M9，本地保存哈希核验后的索引与频率表。B7 / 0.59 测试侧仍为0个、验证侧仅1个；频率分布和谱系多样性仍不均衡，生成器筛选前命中率与正式物理验收尚待验证。[数据位置](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/location.json) · [结构索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v48/catalog/structure_index.csv)
