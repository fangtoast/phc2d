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

开发侧每个主带对的800个结构，用数值误差收缩后的可靠区间合并，得到以下已观测频率外包范围与不连续区间数。外包范围只取最小和最大端点；区间数大于1时中间存在未覆盖空段，任一点即使被覆盖也可能只对应少数结构。相对带宽中位数使用原始带边计算。[全部划分的区间及分位数](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v49/frequency_interval_union_audit.json)

| 主带对 | 开发侧可靠频率外包范围，约 $a/\lambda$ | 合并后区间数 | 相对带宽中位数 |
|---|---:|---:|---:|
| B1–B2 | 0.2508–0.4026 | 1 | 3.31% |
| B2–B3 | 0.3468–0.5010 | 2 | 8.10% |
| B3–B4 | 0.3998–0.6003 | 2 | 3.99% |
| B4–B5 | 0.4604–0.7495 | 2 | 2.24% |
| B5–B6 | 0.5530–0.8318 | 2 | 1.36% |
| B6–B7 | 0.5762–0.8331 | 1 | 1.71% |
| B7–B8 | 0.5449–0.8767 | 8 | 0.85% |
| B8–B9 | 0.6444–1.0365 | 5 | 0.79% |
| B9–B10 | 0.7024–1.3124 | 8 | 0.74% |

区间端点按展示精度四舍五入；精确区间采用严格开区间。该统计是现有主带对样本的观测范围，不是物理可行域，也不代表完整频率范围内训练样本充足。
