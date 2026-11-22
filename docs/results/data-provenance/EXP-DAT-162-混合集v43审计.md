---
title: EXP-DAT-162 混合集v43审计
summary: 混合候选库包含9779个晶胞，九带对的开发、验证和测试数量配额均可唯一分配。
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
evidence_scope: 混合候选库逐晶胞、带对和划分审计及唯一数量分配
dataset_scope: 7592个开发晶胞及2187个冻结评估晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420/remote_v43
---

<!--
  Mixed candidate dataset v43 audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-162 混合集v43审计

混合候选库 v43 包含 **9,779 个不同晶胞**：开发侧7,592个，冻结验证与测试侧合计2,187个。相较 v41，新纳入 [EXP-DAT-172](EXP-DAT-172-B1B9库存复核.md) 的41个和 [EXP-DAT-173](EXP-DAT-173-B1独立场粗筛.md) 的64个稳定开隙晶胞。[逐晶胞审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/audit_v43.json)

按晶胞唯一分配，九个带对均可达到开发800、验证100、测试100的数量配额；一次划分中的晶胞只占一个带对名额。329条附加带对频谱通过校验，归一化母系无跨划分冲突。[数量分配](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/allocation_v43.json)

已生成并下载9,000晶胞均衡数据实体，5项数据和目录文件哈希均与 M9 一致。开发侧 B3 / 0.46、0.49 各预留30个，B7 / 0.57 预留40个；验证和测试侧每个目标各预留5个，每个目标每条母系最多占一个预留名额。开发侧1万次连续条件抽样通过带隙校验，抽样本身不验证生成器效果。[数据清单](../../../data/generated/gap_balanced_9000_v43/dataset_manifest.json) · [实体审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/balanced_v43_audit.json) · [频率分配](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/balanced_v43_allocation.json)

对首版及频率修正版各9,000晶胞，以周期平移、正方晶格旋转和镜像下不超过1%像素差异为阈值，1,800个验证及测试晶胞与其他划分比较，均未发现跨划分近重复。[首版检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/release_cross_split_near_audit.json) · [修正版检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/release_frequency_cross_split_near_audit.json)

首版分配有一项重要频率缺口：候选库开发侧有34个 B3 / 0.57 可靠覆盖晶胞，首版9,000晶胞数据实体没有纳入这些样本；B3 / 0.59 同样为零。频率修正版本维持各带对数量及原试点预留，额外预留开发侧 B3 / 0.57 的30个和 B3 / 0.59 的5个；数据已下载，5项文件哈希与 M9 一致。验证和测试侧仍需补充这些目标频率。[首版频率摘要](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/release_frequency_summary.json) · [修正版清单](../../../data/generated/gap_balanced_9000_v43_frequency/dataset_manifest.json) · [修正版频率覆盖](../../../data/generated/gap_balanced_9000_v43_frequency/frequency_coverage.csv) · [修正分配审计](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/balanced_v43_frequency_audit.json)

按0.01频率间隔查看修正版开发集的主带对分配，B7 的出现范围内有3个采样频率无样本，B9 有28个；分别有20个和34个采样频率的覆盖少于5个结构。频率边界及0.01网格计数不能替代连续覆盖证明。[频率与相对带宽摘要](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/release_frequency_corrected_summary.json)

v43 的10,108条带对复核记录已逐条核验掩膜、求解设置、数值门与带边，未发现不一致；频率修正版的9,329条带对记录另有逐条求解文件索引。在 WSL `meep_env` 对频率修正版每个带对各选一个开发晶胞，在 r128 重算两个已定位带边波矢，9/9 组误差不超过0.0005；这是固定点交叉检查，不是全布里渊区重算或全数据集验收。[身份检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/refinement_identity_summary.json) · [修正版求解索引](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/release_frequency_solver_trace.json) · [WSL固定点检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/wsl_frequency_fixed_edges/results.json) · [前版结果](EXP-DAT-162-混合集v41审计.md) · [建设计划](../../planning/生成式逆向/九带对正带隙数据集建设计划.md)
