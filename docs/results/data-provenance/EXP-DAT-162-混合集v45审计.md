---
title: EXP-DAT-162 混合集v45审计
summary: 候选库9853个，均衡实体纳入B7和B9稀缺频率样本并完成追溯与划分检查。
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
evidence_scope: 混合候选库逐晶胞和求解身份审计、九带对频率预留与跨划分近重复检查
dataset_scope: 7648个开发晶胞及2205个冻结评估晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420/remote_v45
---

<!--
  Mixed dataset v45 candidate audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-162 混合集v45审计

混合候选库 v45 包含 **9,853个不同晶胞**，较 v44 增加38个 B7、B9 稳定开隙开发结构。逐掩膜和带对标签审计完成，329条附加带对频谱通过校验；10,182条带对复核记录逐条核验掩膜、求解设置、数值门与带边，未发现不一致，均衡实体的9,329条带对标签有逐条求解文件索引。[候选库审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/audit_v45.json) · [求解身份检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/refinement_identity_summary.json) · [实体求解索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/release_frequency_solver_trace.json) · [新增结构复核](EXP-DAT-176-B7B9稀缺频率粗筛.md)

M9 已生成 **9,000晶胞**频率预留实体，九带对各分配开发800、验证100、测试100个；开发侧预留 B7 / 0.59 的24个、B9 / 0.95 的8个，并保留 v44 的 B3 目标频率预留。按1%周期对称像素差异阈值，未发现跨划分近重复；1万次连续条件抽样通过带隙检查。[实体审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/balanced_v45_frequency_audit.json) · [频率分配](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/balanced_v45_frequency_allocation.json) · [跨划分检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/release_frequency_cross_split_near_audit.json)

抽取预留的 B7、B9 晶胞各2个，在 WSL `meep_env` 的 r128 下重算两个已定位带边波矢，4/4与 M9 相差不超过0.0005；这是固定点交叉检查，不是全布里渊区重算。[WSL检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/wsl_frequency_fixed_edges/results.json)

均衡实体9,000个晶胞均可定位到原求解输入候选记录。按输入记录中直接标记的方法统计，6,395个为 PWE 引导、657个为独立周期随机场、274个为周期形变、41个为周期偏移；其余1,633个未直接记录生成方法，不能据此推定方法类别。输入记录的可定位性不等于全部几何参数均已恢复。[几何来源统计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/release_geometry_provenance_summary.json) · [逐结构来源](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/release_geometry_provenance_map.json)

这1,633个未直接标注方法的输入记录中，直接记录来源为 F50 的有1,141个、F10 的250个、K5 的114个、DAT008 的35个、孔结构试点1个。剩余92个通过此前开发数据集和原求解输入继续追溯，84个记录为 PWE 引导、8个记录为独立周期场。来源库名称不等同于具体几何生成规则。[来源库统计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/unclassified_source_summary.json) · [跨带对来源追溯](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/overlay_geometry_provenance_summary.json)

完整 HDF5 位于 M9，本地保存哈希核验后的结构索引、带隙区间与频率表。B3 / 0.59 测试侧仍无可靠覆盖，其他频率的样本也不均衡；正式物理验收和生成器筛选前命中率仍需验证。[数据位置](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/location.json) · [结构索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/catalog/structure_index.csv) · [频率覆盖](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/catalog/frequency_coverage.csv) · [v44结果](EXP-DAT-162-混合集v44审计.md)

在开发集主带对分配中，以0.01频率间隔查看出现范围，B7有4个采样频率无样本、19个少于5个结构，B9分别为28个、34个。网格计数不证明连续频率均覆盖。[频率与相对带宽摘要](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v45/release_frequency_summary.json)
