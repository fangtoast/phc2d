---
title: EXP-DAT-040 B3目标分类主动选样
summary: 直接分类提高部分留出母系检出，但跨种子不稳定且存在误报。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-040
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 三策略三种子固定池回放及单开发母系81点诊断
dataset_scope: EXP-DAT-034的608个硬掩膜和固定划分
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-040_202611212240
---

# EXP-DAT-040 B3目标分类主动选样

直接分类 B3–B4 / 0.46 在开发池的192次查询中，三个目标选样种子分别找到43、37、43个密集确认命中；对应随机选样为20、21、20个。目标选样命中仍全部来自两条训练侧母系，对新母系的表现不稳定。[物理复核对照](../../../runs/20261121/EXP-DAT-040_202611212240/refined_comparison.json)

| 种子 | 目标选样：已复核命中 | 留出母系：81点真阳性 / 19 | 留出母系：假阳性 / 29 |
|---|---:|---:|---:|
| 20261209 | 43 | 0 | 1 |
| 20261210 | 37 | 19 | 13 |
| 20261211 | 43 | 0 | 1 |

留出的 F50:48222 是已参与开发讨论的单条母系，48个结构中19个为81点粗标签正例，其中16个已有密集复核支持。表中检出使用的是81点真值和集成概率0.5阈值，不能将19个预测都当成密集确认命中；正例损失加权为10，输出未经过概率校准。[留出母系诊断](../../../runs/20261121/EXP-DAT-040_202611212240/heldout_mother_diagnostic.json)

相比[带边回归](EXP-DAT-034-B3目标主动学习.md)，直接分类在一个种子能检出该母系粗正例，但伴随13个误报，其余两个种子均漏掉全部正例。这是开发回放而非独立验证，不足以证明对新拓扑的可靠学习。分类器固定在0.46，不能替代最终的连续频率条件生成器；后续需增加独立母系并冻结新的验证组，再比较召回、误报和同预算物理查询收益。
