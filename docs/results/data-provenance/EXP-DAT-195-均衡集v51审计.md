---
title: EXP-DAT-195 均衡集v51审计
summary: 候选库扩至10102个晶胞，均衡实体保留9000个并补入B9稀缺评估候选。
page_type: evidence
status: draft
audience: 数据集负责人与条件生成研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-195
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 候选扩充、频率保持分配、评估替换和增量求解身份审计
dataset_scope: 10102个候选晶胞与9000个均衡实体晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-195_202611232100
---

<!--
  Frequency-preserving v51 balanced dataset audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-195 均衡集v51审计

在 v50 基础上加入19个已验证晶胞后，v51 候选库含 **10,102个不同晶胞**；均衡实体仍为 **9,000个**，九个带对各有开发800、验证100、测试100个。原 v50 保留，新实体新增11个开发晶胞和8个探索性评估晶胞，并按配额替换同划分旧晶胞。[候选审计](../../../runs/20261123/EXP-DAT-195_202611232100/candidate_v51_audit.json) · [实体审计](../../../runs/20261123/EXP-DAT-195_202611232100/release_audit.json)

| 主带对 / 目标 | v50 开发 / 验证 / 测试 | v51 开发 / 验证 / 测试 |
|---|---:|---:|
| B7–B8 / 0.59 | 102 / 18 / 17 | 102 / 18 / 17 |
| B9–B10 / 0.82 | 63 / 3 / 0 | 63 / 4 / 1 |
| B9–B10 / 0.95 | 9 / 0 / 3 | 9 / 1 / 4 |

逐划分、逐主带对比较0.00–1.50、步长0.01的可靠覆盖结构数，均未比 v50 减少。该网格检查不证明连续频率处处有样本；按开发至少20个、验证至少5个不同谱系的探索性门槛，B9仍无达标网格点。[频率表](../../../runs/20261123/EXP-DAT-195_202611232100/data/generated/gap_balanced_9000_v51_frequency/frequency_coverage.csv) · [支持诊断](../../../runs/20261123/EXP-DAT-195_202611232100/frequency_training_support_diagnostic.json)

对于用户举例的0.23，检查全部九带对、三个划分及主次认证标签后，v51 当前没有可靠带隙覆盖结构。这是已收集数据的缺口，不能据此断定0.23在固定物理域中不可实现。[0.23覆盖诊断](../../../runs/20261123/EXP-DAT-195_202611232100/frequency_023_diagnostic.json)

将候选库各带对经不确定度收紧的认证区间直接求并集，可见外侧频率范围内仍有未覆盖区间。例如 B8–B9 的约0.62841–0.64135、B7–B8 的约0.90996–0.91774之间没有可靠覆盖记录；B9–B10 在约1.14127–1.30470之间也没有。区间并集覆盖不代表各频率有足量或独立母系样本；未覆盖也不代表该频率物理上不可实现。[连续区间并集](../../../runs/20261123/EXP-INV-025_202611232330/candidate_frequency_union.json)

v50 的1,800个评估晶胞中，1,792个在 v51 保持数组和属性一致；其余8个按记录替换为8个新增评估晶胞。新增批次通过来源冻结清单及既有1%周期对称跨划分近重复检查链；EXP-DAT-193 的事后改频清单与原冻结清单逐项比较，1,024个候选的结构身份和划分均未改变。候选库10,431条和实体9,327条带对认证均可追溯，19条新增认证逐项检查了掩膜、数值门和带边。[替换记录](../../../runs/20261123/EXP-DAT-195_202611232100/frequency_swap_audit.json) · [冻结身份](../../../runs/20261123/EXP-DAT-195_202611232100/frozen_identity_audit.json) · [求解身份](../../../runs/20261123/EXP-DAT-195_202611232100/solver_trace_summary.json)

开发集10,000次连续条件抽样均落在相应可靠带隙，覆盖九带对；这验证数据条件抽样，并非生成器命中率。完整 HDF5 存于 M9，本地保留哈希核验索引。新增评估样本由历史观察引导，属于探索性补样，不是最终隐藏测试；正式物理验收、频率留出和生成器筛选前命中率仍待完成。[数据位置](../../../runs/20261123/EXP-DAT-195_202611232100/location.json) · [v50对照](EXP-DAT-191-均衡集v50审计.md) · [实验方案](../../../experiments/research/EXP-DAT-195-均衡集冻结候选更新.md)

按保留更多开发样本、训练时再均衡采样的原则，从候选库补入626个原开发侧晶胞，形成 **9,626个晶胞的几何导出**：开发7,826、验证900、测试900。新增晶胞与原1,800个评估晶胞之间，按64×64掩膜40像素、周期平移及正方晶格对称的近重复门检查，未发现匹配；原9,000个掩膜和认证记录逐项保持一致。扩充版保存掩膜及认证记录，原物理频谱仍以来源 HDF5 和清单为准；10,000次开发抽样覆盖全部九带对。该检查不能替代独立隐藏测试。[近重复统计](../../../runs/20261123/EXP-INV-025_202611232330/candidate_extra_near_summary.json) · [导出身份](../../../runs/20261123/EXP-INV-025_202611232330/training_geometry_expanded_v51/manifest.json) · [抽样审计](../../../runs/20261123/EXP-INV-025_202611232330/expanded_sampling_audit.json) · [扩充数据对照](../../../experiments/research/EXP-INV-026-扩充开发数据配对试点.md)

在此几何导出上补入13个生成器开发候选后，扩充版含 **9,639个晶胞**。已按九带对和开发、验证、测试划分，在0.00–1.50的0.01频率网格统计可靠覆盖的不同晶胞数和母系数；覆盖区间按带边不确定度收紧，网格计数不代表网格之间均有足够样本。[扩充来源](../inverse/EXP-INV-026-扩充开发数据对照.md) · [频率覆盖表](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_generator13_v51_frequency/frequency_coverage.csv) · [统计身份](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_generator13_v51_frequency/summary.json)

再加入 EXP-DAT-198 的27个稳定开隙开发晶胞后，扩充几何集为 **9,666个晶胞**，开发7,866、验证900、测试900；这不改变 v51 原候选库和9,000晶胞均衡实体。新几何集的九带对逐划分频率覆盖已重新统计。[复核与去重](EXP-DAT-198-B4目标主动选样.md) · [新版频率表](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_active27_v51_frequency/frequency_coverage.csv)

EXP-DAT-199 再加入23个经密集复核及近重复检查的开发晶胞，扩充几何集现为 **9,689个晶胞**，开发7,889、验证900、测试900；原 v51 均衡实体仍为9,000个。[本批结果](EXP-DAT-199-B4回灌前瞻对照.md) · [频率表](../../../runs/20261123/EXP-DAT-199_202611231730/training_geometry_dat199_v51_frequency/frequency_coverage.csv)

作为补样优先级诊断，在0.01频率网格上暂用开发至少20个不同母系、验证和测试各至少5个不同母系的门槛：B8–B9有2个网格点满足，B9–B10没有满足的网格点。这是探索性筛查，不是已确定的数据配额，也不表示其他频率不可实现或不适合训练；当前评估晶胞仍属探索性样本。[各带对网格支持](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_active27_v51_frequency/exploratory_support.json)
