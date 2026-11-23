---
title: EXP-DAT-191 均衡集v50审计
summary: 候选库扩至10083个晶胞，均衡实体保持9000个且B7目标频率开发样本增至102个。
page_type: evidence
status: draft
audience: 数据集负责人与条件生成研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-191
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 候选扩充、均衡分配、频率比较、冻结划分及求解身份增量审计
dataset_scope: 10083个候选晶胞和9000个均衡实体晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-191_202611231700
---

<!--
  Frequency-preserving v50 balanced dataset audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-191 均衡集v50审计

在 v49 候选库中加入114个已验证开发晶胞后，v50 候选库有 **10,083个不同晶胞**；均衡实体仍为 **9,000个**，九个带对各为开发800、验证100、测试100。B7–B8 / 0.59 的主带对开发结构由49个增至 **102个**，验证和测试分别保持18、17个。[构建与配额审计](../../../runs/20261123/EXP-DAT-191_202611231700/release_audit.json) · [频率表](../../../runs/20261123/EXP-DAT-191_202611231700/data/generated/gap_balanced_9000_v50_frequency/frequency_coverage.csv)

| 带对与目标 | v49 开发 / 验证 / 测试 | v50 开发 / 验证 / 测试 |
|---|---:|---:|
| B7–B8 / 0.59 | 49 / 18 / 17 | 102 / 18 / 17 |
| B9–B10 / 0.82 | 62 / 3 / 0 | 63 / 3 / 0 |
| B9–B10 / 0.95 | 8 / 0 / 3 | 9 / 0 / 3 |
| B9–B10 / 0.96 | 10 / 1 / 2 | 11 / 1 / 2 |

验证和测试的1,800个晶胞逐项比较后，数组与属性均与 v49 一致。对0.00–1.50、步长0.01的网格，各划分及主带对的可靠覆盖结构数均未比 v49 减少；这不证明连续频率处处有样本，也不意味着稀缺频率数量已足够。[实体审计](../../../runs/20261123/EXP-DAT-191_202611231700/release_audit.json) · [交换记录](../../../runs/20261123/EXP-DAT-191_202611231700/frequency_swap_audit.json)

以开发至少20个、验证至少5个不同谱系为探索性门槛，B1至B8分别有8、11、10、12、9、9、4、5个0.01频率网格点达到门槛，B9仍为0个；这些数量与 v49 相同。该诊断只用于定位训练缺口，不代表正式生成器验收。[支持点诊断](../../../runs/20261123/EXP-DAT-191_202611231700/frequency_training_support_diagnostic.json)

对 v50 的9,000个晶胞逐一读取已保存频谱后，B1至B10在开发、验证、测试三个划分中的各带频率最小值与最大值均与 [v49逐带表](EXP-DAT-162-混合集v49审计.md) 相同。开发集 B1 为0–0.5194，B10 为0.5907–1.3817，单位均为归一化频率 $a/\lambda$。这只是不同晶胞和已存波矢点的观测外包范围，不能理解为单个结构的带宽或连续频率的样本充足程度；保存的频谱采样密度也不完全相同。[v50逐带频率统计](../../../runs/20261123/EXP-DAT-191_202611231700/band_frequency_ranges.json)

旧版跨划分检查与新增114个晶胞的1%周期对称近重复检查串联，均无验证、测试泄漏；候选库10,412条带对认证和实体9,327条认证均可追溯到求解身份，新增114条核对了掩膜、数值门和带边。开发集10,000次连续条件抽样均落在对应可靠带隙内部，覆盖九个带对。[身份与近重复检查链](../../../runs/20261123/EXP-DAT-191_202611231700/solver_trace_summary.json) · [实体求解索引](../../../runs/20261123/EXP-DAT-191_202611231700/release_solver_trace.json)

完整 HDF5 存于 M9，本地保留哈希核验后的索引和统计。上述是已有 M9 密集复核数据及增量审计，新增样本的 WSL 固定带边点抽查不等于全布里渊区重算；频率留出实验、生成器筛选前命中率与正式物理验收仍待完成。[数据位置](../../../runs/20261123/EXP-DAT-191_202611231700/location.json) · [v49对照](EXP-DAT-162-混合集v49审计.md) · [实验方案](../../../experiments/research/EXP-DAT-191-均衡集开发侧频率扩充.md)
