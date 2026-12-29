---
title: EXP-INV-592 原样漏峰与设计增益分解
summary: 五峰选址在两批中都减少了竞争点反超，预留组无原样漏峰的 70 例仍新增 5 个正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-592
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原样漏峰与设计增益分解
dataset_scope: 584 与 589 的 97 和 75 个起点，原样及四种终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-592_202612202328
---

# 原样漏峰与设计增益分解

将五峰最小相对单峰的有符号宽度增量，拆成第四带最低值升高、原第三带峰位置频率降低及第三带其他位置反超幅度缩小。三项逐例相加还原净增量，下表按组取平均，单位为归一化频率的百万分之一。

| 组别 | 第四带谷 | 原第三带峰位置 | 反超幅度缩小 | 净增宽 |
|---|---:|---:|---:|---:|
| 开发 97 | −85 | −517 | +1255 | +654 |
| 预留 75 | +39 | −614 | +1378 | +803 |

五峰对原峰位置压低较少，但减少了其他位置反超的幅度。第一竞争点未高于原峰超过 1e−7 的预留 70 例，平均增宽 638，配对 95% 区间 [402,902]，新增 5 个正宽、丢失 0 个。另 5 个起点已有更高位置，新增 2 个。开发组对应 95 例新增 5 个、丢失 0 个，另 2 例丢失 1 个。

以上是对已采样带边的代数分解。未检出更高点不能排除连续域遗漏，也不能由此确认模态交换。保留 589 的整组判断。

[开发](../../../runs/20261220/EXP-INV-592_202612202328/development.csv) · [预留](../../../runs/20261220/EXP-INV-592_202612202328/reserve.csv) · [核验](../../../runs/20261220/EXP-INV-592_202612202328/verified.sha256)

[方案](../../../experiments/research/EXP-INV-592-原样漏峰与设计增益分解.md) · [统计](../../../runs/20261220/EXP-INV-592_202612202328/metrics.json)
