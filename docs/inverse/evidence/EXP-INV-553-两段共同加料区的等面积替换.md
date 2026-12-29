---
title: EXP-INV-553 两段共同加料区的等面积替换
summary: 共同两段加料未稳定提高带宽，交互分支第二段替换伴随第三带峰转移。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-553
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两段共同加料区的等面积替换
dataset_scope: 59410 两分支各 16 个去料背景，每背景四种等面积加料组合
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-553_202612202101
---

# 两段共同加料区的等面积替换

两段共同位置合用，相对其他八个加料位置在形状分支仅赢 8/16，交互分支仅赢 2/16。平均带宽分别变化 +113、−227 个归一化频率百万分之一。未通过双段优势判据。

| 分支 | A 段主效应 | B 段主效应 | 两段交互 | CD、AD、CB、AB 名义正宽数 |
|---|---:|---:|---:|---|
| 形状 | +142 | −30 | +72 | 9、13、4、9 |
| 交互 | −84 | −142 | −273 | 16、16、13、6 |

表中效应单位同上。交互分支固定 A 段后，AD 的第三带峰纵坐标在 0.319 至 0.333，换成 AB 后全部移到 0.221 至 0.250。CB 与 AB 的峰位置逐背景相同。第四带谷一直在区角。该观察来自事后检查，D 为分散位置，尚不能分离加料形状与位置。下一步固定四格水平线段并改变接入位置。

[逐例](../../../runs/20261220/EXP-INV-553_202612202101/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-553_202612202101/verified.sha256)

[方案](../../../experiments/research/EXP-INV-553-两段共同加料区的等面积替换.md) · [统计](../../../runs/20261220/EXP-INV-553_202612202101/metrics.json)
