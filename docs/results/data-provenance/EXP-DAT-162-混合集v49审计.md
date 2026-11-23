---
title: EXP-DAT-162 混合集v49审计
summary: 9969个候选晶胞形成九带对均衡实体，B7目标频率获得独立验证与测试样本。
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
evidence_scope: 均衡实体频率分配、跨划分近重复和求解身份增量审计
dataset_scope: 9000个均衡晶胞及9969个候选晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420/remote_v49
---

<!--
  Balanced dataset v49 audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-162 混合集v49审计

由 **9,969个不同候选晶胞**分配的 v49 均衡实体包含9,000个晶胞，九个带对各有开发800、验证100、测试100个。B7 / 0.59 在主带对分配中的开发、验证、测试分别有49、18、17个可靠覆盖结构，其中验证和测试各新增17个独立冻结结构。[候选库](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/audit_v49.json) · [实体审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/balanced_v49_frequency_audit.json) · [新增样本复核](EXP-DAT-182-B7冻结评估粗筛.md)

相对 v48，在0.01频率网格及各划分主带对分配中，原有非零频率点没有消失，原有数量不超过5的频率点没有减少；这不意味着连续频率全覆盖或所有频率数量不变。[频率对照](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/frequency_coverage_comparison.json) · [v48审计](EXP-DAT-162-混合集v48审计.md)

按1%周期对称像素差阈值，全部1,800个验证与测试晶胞未发现跨划分近重复。候选库10,298条带对记录均逐条核对掩膜、求解身份及带边；另有基于 v46 结果的增量交叉检查，实体9,328条带对标签均可追溯。[跨划分检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/release_frequency_cross_split_near_audit.json) · [完整身份审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/refinement_identity_summary.json) · [增量交叉检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/refinement_incremental_identity_summary.json) · [实体求解索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/release_frequency_solver_trace.json)

抽取 B7 验证和测试各2个新晶胞，在 WSL `meep_env` 的 r128 下重算两个已定位带边波矢，4/4与 M9 相差不超过0.0005；这是固定波矢交叉检查，不是全布里渊区重算。[固定带边检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/wsl_frequency_fixed_edges/results.json)

完整 HDF5 位于 M9，本地保存哈希核验后的索引与频率表。其他频率分布和谱系多样性仍不均衡，生成器筛选前命中率与正式物理验收尚待验证。[数据位置](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/location.json) · [频率表](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/catalog/frequency_coverage.csv)

以0.01频率网格、主带对分配及“开发至少20个不同谱系、验证至少5个”为探索性支持门槛，B1至B8分别有8、11、10、12、9、9、4、5个频率点，B9为0个。该门槛用于定位训练准备缺口，不证明频率可行域，也不是正式生成器验收。[训练支持诊断](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/frequency_training_support_diagnostic.json)
