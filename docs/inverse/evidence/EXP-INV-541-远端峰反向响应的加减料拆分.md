---
title: EXP-INV-541 远端峰反向响应的加减料拆分
summary: 去料解释两个起点远端频移均值差的约六成。59410 两个大剂量终点的原第三带模态均与第四带重叠更大。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-541
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 远端峰反向响应的加减料拆分
dataset_scope: 36833 与 59410 的四个终点掩膜，B3–B4 TE，固定三点、两档网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-541_202612202006
---

# 远端峰反向响应的加减料拆分

同样按两峰场能量差提升远端相对 X 的频差，36833 的远端峰升高，59410 的远端峰下降。造成这一差别的最大一项是仅去料的频移。三个剂量、两个网格下，该项均解释两起点间均值差的一半以上。

| 256 网格交换格数 | 加料差 | 去料差 | 联合残差之差 | 总差 |
|---|---:|---:|---:|---:|
| 4 | 947 | 1790 | 770 | 3508 |
| 8 | 1952 | 3760 | 885 | 6597 |
| 12 | 2495 | 4999 | 686 | 8180 |

单位为归一化频率的百万分之一，分别取每个起点两分支平均后按 36833 减 59410 计算，分项独立取整。12 格时去料项占 61.1%。36833 的去料使远端第三带上移约 0.0066 至 0.0068，59410 只上移约 0.0015 至 0.0019，后者被加料引起的下降抵消。两者的第四带 M 点均上移，36833 的上移不足以抵消第三带峰升高。

在 256 网格的联合交换终点，59410 两分支原第三带留在第三带的投影权重为 0.328 和 0.474，最大投影均落在第四带。36833 对应值为 0.867 和 0.856，均以第三带为主。192 网格复现了归属。端点投影不能判断中间是否发生简并，542 继续沿插值路径检查。

[逐例](../../../runs/20261220/EXP-INV-541_202612202006/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-541_202612202006/verified.sha256)

[方案](../../../experiments/research/EXP-INV-541-远端峰反向响应的加减料拆分.md) · [统计](../../../runs/20261220/EXP-INV-541_202612202006/metrics.json)
