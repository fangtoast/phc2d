---
title: EXP-INV-195 新母系缺口响应
summary: 16 组均选中四点最优缺口，12 组超过原样，尚无四点以外的压力案例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-195
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 新母系缺口响应
dataset_scope: 174 顺序 64 至 79，128 个子体与 59 个加密有限元结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-195_202612191602
---

# 新母系缺口响应

用母体四点的场能量预测挖去介质后的频移，16 个母系均选中了八个候选中四点带隙最大的缺口。四点秩相关的中位数为 1。仅使用母体原极值点的预测也选中完全相同的 16 个缺口。本批无法证明重选带边的额外价值。

| 方案 | 全区有限元估计的平均相对带隙 | 开隙组数 |
|---|---:|---:|
| 原样 | 7.2134% | 16 |
| 预测首选 | 7.3269% | 16 |
| 预测末选 | 7.0587% | 16 |
| 随机首例 | 7.1389% | 16 |

预测首选比随机首例平均提高 0.1879 个百分点，按母系配对重采样的 95% 区间为 0.1048 至 0.2762 个百分点。14 组提高，2 组选中相同缺口。四点下相对全部八个候选均值提高 0.1478 个百分点。和原样比，12 组提高，65、67、71、78 四组退步。下一步加入保持原样的选项。

16 组均符合首个朝向的条件。候选在计算子体前冻结。59 个不同结构在 16×16 全区扫描与局部加密后，复算的候选极值均未超出四点。所有母体原本已有带隙，缺乏闭隙与真实转移检验。[16 个母体与三个反例的周期平移和 D4 最小差异](../../../runs/20261219/EXP-INV-195_202612191602/isolation.log)均超过 16%。顺序基于 174 的几何隔离，独立性限于本轮机制选样，不保证与历史训练完全隔离。仅限小缺口，场计算有成本，不能推断三任务同预算优势。

M9 64 核 56 秒。WSL 核验母体身份、几何、预测、网格、候选和汇总。

[方案](../../../experiments/research/EXP-INV-195-新母系缺口响应.md) · [指标](../../../runs/20261219/EXP-INV-195_202612191602/metrics.json) · [逐例](../../../runs/20261219/EXP-INV-195_202612191602/cases.csv) · [附加诊断](../../../runs/20261219/EXP-INV-195_202612191602/diagnosis.log) · [核验](../../../runs/20261219/EXP-INV-195_202612191602/verification.log)
