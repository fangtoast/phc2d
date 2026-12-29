---
title: EXP-INV-575 增去料分带响应的独立起点
summary: 新随机场初筛 97 个起点，全部通过几何去重
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-575
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 增去料分带响应的独立起点
dataset_scope: 131072 个新随机场，四个高对称点 FEM 初筛
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-575_202612202214
---

# 增去料分带响应的独立起点

在 131072 个新种子中，有 97 个在四点初筛时第三、第四带重叠不超过 0.01，且第三带最高两值差小于 0.002。与 42839 个历史参考及本批更早候选做平移及正方形对称去重，没有距离在 2% 以内的重复，保留全部 97 个。

进入原样峰谷定位与互补分组复验。不按后续峰位、开隙难度或接触数剔除样本。初筛对高对称点竞争有所偏好，不代表生成模型总体。

[起点顺序](../../../runs/20261220/EXP-INV-575_202612202214/ids.csv) · [核验](../../../runs/20261220/EXP-INV-575_202612202214/verified.sha256)

[方案](../../../experiments/research/EXP-INV-575-增去料分带响应的独立起点.md) · [统计](../../../runs/20261220/EXP-INV-575_202612202214/metrics.json)
