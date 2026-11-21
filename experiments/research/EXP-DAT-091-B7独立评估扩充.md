---
title: EXP-DAT-091 B7 独立评估扩充
summary: 在求解前锁定新母系和划分，补充 B7 目标频率评估晶胞。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-052, EXP-DAT-059, EXP-DAT-064, EXP-DAT-091]
---

# EXP-DAT-091 B7 独立评估扩充

当前均衡试点的验证、测试频率配额仅为兼容性示例。本实验在任何本批物理求解前，以独立种子生成验证和测试各512个周期场母体，锁定掩膜、母系和划分。每个母体按固定 B7 / 0.57 的 PWE 参数生成一个二值后代，保留原划分；本批标签不得用于训练、模型选参或改变筛选规则。[配置](../../configs/research/exp_dat_091_b7_frozen_evaluation_expansion.yaml)

母体及后代先分别与已有开发、冻结评估、当前在算候选以及各自批内结构按周期平移、D4 对称和40像素阈值筛重；后代仅允许与自身母体匹配。隔离其他匹配及其相关母系，并将本批全部母体和后代列入后续开发候选的排除参考。然后统一对保留后代执行81点全 BZ 十带 MPB。

按预先冻结的候选顺序，每个划分最多选择96个粗覆盖0.57的不同母系做密集全 BZ 和分辨率复核。保留失败、数值不稳定和缺额，不自适应从本批未选对象补抽；每个合格结构保留来源、母系、划分和实际频谱。报告验证和测试各自的稳定开隙、可靠频率覆盖、与开发侧近重复情况及成本。该批用于建设独立评估集，不是生成器成绩；若仍不足100个，缺额继续用新的预冻结候选补齐。

划分、筛查及物理复核结果见 [B7独立评估结果](../../docs/results/data-provenance/EXP-DAT-091-B7独立评估粗筛.md)。
