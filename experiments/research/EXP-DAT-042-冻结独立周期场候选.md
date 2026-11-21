---
title: EXP-DAT-042 冻结独立周期场候选
summary: 在物理求解之前固定独立周期场候选的验证与测试组。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-034, EXP-DAT-040]
---

# EXP-DAT-042 冻结独立周期场候选

在任何 MPB 标签产生前，从独立随机种子生成256个验证和256个测试周期场晶胞，按种子固定母系与划分；每个场按随机截止频率和材料占比分位数二值化。排除已知原始正例、DAT009、开发和验证掩膜中的周期平移及 D4 等价结构，且禁止候选之间周期等价。保存种子、掩膜、划分、排除集和冻结清单的哈希。[配置](../../configs/research/exp_dat_042_frozen_fields.yaml)

依冻结清单对全部512个晶胞统一求81点全BZ十带 TE MPB，记录全部谱而非仅目标是否命中。后续入库前分别对需要的主带对执行密网格和空间分辨率复核，按预先固定的配额与物理判据选样；仅查看数据完整性与覆盖数量，测试组不参与模型训练、选参或策略选择。完整近重复和谱系泄漏审计通过前，不将任何候选宣称为正式独立盲测。单一随机场族的零命中也不表示物理不可行。
