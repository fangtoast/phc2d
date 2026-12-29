---
title: EXP-INV-417 十八号增减料与区内峰谷
summary: 十八号主要靠带隙中心回调，增减料直接相加高估目标裕量
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-417
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 十八号增减料与区内峰谷
dataset_scope: 起点 18 目标 0.49，三组八组合局部有限元对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-417_202612201034
---

# 十八号增减料与区内峰谷

第 18 号邻域法终点相对四点物理法终点，带隙更窄，中心更接近目标。保留共同的增 2、减 94 个像素，比较旧法独有的减 49 与邻域法独有的减 20、增 28。以下均沿用 396 的统一频率校正，单位为归一化频率的百万分之一。

| 局部网格 | 旧终点裕量 | 邻域终点裕量 | 中心偏差减少 | 半宽变化 | 裕量变化 |
|---|---:|---:|---:|---:|---:|
| 128 | −3568 | +99 | +4040 | −373 | +3667 |
| 192 | −3447 | −108 | +3708 | −370 | +3338 |

**增减料为何要一起看？** 192 网格下，共同修改的裕量为 −743。单独加上邻域法的增料组为 −1790，单独加上去料组为 −2487，两者同时加入为 −108。三组各自的裕量贡献都随其余组别改变符号，无一满足方向稳定条件。

将两组各自的上下带边位移相加再求裕量，得到 +899。实算上带边比相加预测低 1008，下带边高 173。裕量的有利组合效果主要来自目标对两侧带边取较小值，带边响应本身的非加性在该例抵消部分收益。尚不能归因于特定模态耦合。

不作统一偏移校正时，邻域终点在 128 与 192 网格分别为 +184 与 +328。校正取值会影响命中判定。[416](../../../experiments/research/EXP-INV-416-带边邻域调频全区复核.md) 复核终点，本例的几何分组同时改变用量和位置，不能外推为普遍规律。

[组合与峰谷](../../../runs/20261220/EXP-INV-417_202612201034/choices.csv) · [频率校正](../../../runs/20261220/EXP-INV-417_202612201034/offset.csv) · [分解](../../../runs/20261220/EXP-INV-417_202612201034/interaction.csv) · [核验](../../../runs/20261220/EXP-INV-417_202612201034/interaction.sha256)

[方案](../../../experiments/research/EXP-INV-417-十八号增减料与区内峰谷.md) · [统计](../../../runs/20261220/EXP-INV-417_202612201034/metrics.json)
