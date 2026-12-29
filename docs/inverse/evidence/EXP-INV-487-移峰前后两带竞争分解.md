---
title: EXP-INV-487 移峰前后两带竞争分解
summary: 两批移峰后增宽主要来自第三带峰下降，第四带谷下降抵消部分收益
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-487
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰前后两带竞争分解
dataset_scope: 452 和 482 每批十五个移出四点起点，287 点 FEM 事后回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-487_202612201620
---

# 移峰前后两带竞争分解

| 数据 | 第三带峰降低 | 第四带谷升高 | 净增宽 | 增宽数 |
|---|---:|---:|---:|---:|
| 452 | +0.001592 | −0.000294 | +0.001298 | 15/15 |
| 482 | +0.001925 | −0.000511 | +0.001414 | 14/15 |

第三带贡献的 95% 区间分别为 [0.000829, 0.002329] 和 [0.001146, 0.002733]。两组各有 11 例第四带谷下降。68381 的第三带峰降低 0.000087，第四带谷降低 0.000118，净损失 0.000031。

遗漏峰高与最终增宽的秩相关为 0.21、−0.04，按更新后的场重评两套首步修改为 0.40、0.42。该相关性只用于提出假设。后续需检验在峰位切换时同时保护第四带谷是否能超过直接更新，且复核全区结果。482 分解在方案登记前已查看。

[逐例](../../../runs/20261220/EXP-INV-487_202612201620/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-487_202612201620/verified.sha256)

[方案](../../../experiments/research/EXP-INV-487-移峰前后两带竞争分解.md) · [统计](../../../runs/20261220/EXP-INV-487_202612201620/metrics.json)
