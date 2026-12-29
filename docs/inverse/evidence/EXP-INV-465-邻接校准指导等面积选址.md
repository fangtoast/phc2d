---
title: EXP-INV-465 邻接校准指导等面积选址
summary: 邻接校准比直接更新多一例正宽，平均宽度优势未通过两项联合判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-465
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接校准指导等面积选址
dataset_scope: 78 个开发起点，五步等面积交换，287 点 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-465_202612201505
---

# 邻接校准指导等面积选址

在当前掩膜上只放大两邻增料的第三带预测响应，五步内两邻增料次数由 827 增至 1032。直接更新、邻接校准和统一校准的正宽数分别为 62、63、61，统一校准选择两邻 872 次。

宽度与带边差以归一化频率的百万分之一计，均为邻接校准减对照。

| 对照 | 第三带峰差 | 第四带谷差 | 平均宽度差 | 双侧 97.5% 区间 | 改善 / 退步 |
|---|---:|---:|---:|---:|---:|
| 直接更新 | −214.7 | −136.2 | 78.5 | [−0.62, 161.31] | 46 / 31 |
| 统一校准 | −2.9 | 97.3 | 100.2 | [25.86, 174.54] | 47 / 29 |

相对直接更新，第三带峰下降的收益被第四带谷下降抵消了约六成。30165、47419 新增正宽，73783 失去正宽。相对统一校准同样新增两例，无损失。只有后一项区间排除零，未通过联合判据。继续按冻结方案在 468 检验独立样本，不能将本批正宽当作全区确认开隙。

[逐例选址](../../../runs/20261220/EXP-INV-465_202612201505/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-465_202612201505/verified.sha256)

[方案](../../../experiments/research/EXP-INV-465-邻接校准指导等面积选址.md) · [统计](../../../runs/20261220/EXP-INV-465_202612201505/metrics.json)
