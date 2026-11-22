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

v43 的10,108条带对复核记录已逐条核验掩膜、求解设置、数值门与带边，未发现不一致。跨划分近重复、其余频率覆盖及正式 WSL 物理验收仍需核验。[复核身份检查](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/refinement_identity_summary.json) · [来源查找](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v43/refinement_provenance_summary.json) · [前版结果](EXP-DAT-162-混合集v41审计.md) · [建设计划](../../planning/生成式逆向/九带对正带隙数据集建设计划.md)
