---
title: EXP-INV-344 全边界主动选址
summary: 三圈全边界首选带宽超过同模型随机池首选，未稳定超过全边界能量和一圈方法。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-344
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 全边界主动选址
dataset_scope: 317 首个开发起点的枚举检查，326 后 32 个起点四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-344_202612200456
---

# 全边界主动选址

用 [317](EXP-INV-317-集中选址与邻域独立验证.md) 第一个起点核查选址程序，增料三档各有 219 个不同修改，减料三档分别有 218、217、218 个。仅能量、一圈和三圈模型的 18 个首选中，只有一个落在该组的原随机候选池内。该检查只证明搜索范围发生变化，未复算这些设计的性能。

[343](EXP-INV-343-分圈介质响应与选址.md) 的模型系数和选址规则已冻结。M9 作业 8837907 完成 32 个起点的六组选择。三圈模型全边界首选有 178/192 落在原随机池外，180/192 比原样更宽。起点平均带宽在 30/32 优于同法随机池首选。三项配对结果如下。

| 三圈全边界相对 | 四点平均带宽增量 | 98.33% 区间 |
|---|---:|---:|
| 三圈随机池 | 0.001556 | [0.001120, 0.002034] |
| 全边界仅能量 | 0.000021 | [−0.000042, 0.000099] |
| 全边界一圈 | 0.000002 | [−0.000049, 0.000055] |

三项未全部通过。扩大候选范围有收益，同时三圈预测减实算的平均偏差由 0.000287 增至 0.000664。后续优先用仅能量全边界作对照。只有首选结构进入新增求解，无法计算全边界最优带宽损失。

[实算](../../../runs/20261220/EXP-INV-344_202612200456/metrics.json) · [核验](../../../runs/20261220/EXP-INV-344_202612200456/verified.sha256)

[方案](../../../experiments/research/EXP-INV-344-全边界主动选址.md) · [冻结摘要](../../../runs/20261220/EXP-INV-344_202612200456/frozen.sha256) · [选址程序](../../../runs/20261220/EXP-INV-344_202612200456/field.py)
