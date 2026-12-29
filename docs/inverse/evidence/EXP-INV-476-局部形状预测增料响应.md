---
title: EXP-INV-476 局部形状预测增料响应
summary: 三乘三形状预测将频降绝对误差从 32.5 降至 17.1 个百万分之一，排序正确 59/66。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-476
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 局部形状预测增料响应
dataset_scope: 470 的 78 对训练，472 的 66 对迁移回放，固定第三带峰位。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-476_202612201554
---

# 局部形状预测增料响应

把中心周围的周期三乘三窗口按旋转和镜像合并，按训练样本估计完整填充对初始场响应的修正系数。在另一批 66 对位置中，全部局部形状在训练中出现过。与只按正交邻接数取训练均值相比，频降平均绝对误差下降 47.4%。

| 指标 | 只看邻接数 | 局部形状 | 差的双侧 97.5% 区间 |
|---|---:|---:|---:|
| 归一化频降平均绝对误差 | 0.1497 | 0.0820 | [−0.0858, −0.0473] |
| 实际频降平均绝对误差（百万分之一） | 32.50 | 17.09 | [−20.64, −10.41] |
| 两个增料位置排序正确 | 54/66 | 59/66 | 未检验 |

两邻样本中，训练和迁移各只有 5 和 3 例相对两侧接触。更常见的是直角。把两个邻点转到右和下，限定右下为介质、左上为空气。事后分组中，右上与左下皆空时，训练和迁移的平均归一化频降为 0.885 和 0.987（27 和 17 例）。其中一处有介质时为 1.383 和 1.400（43 和 45 例）。不同晶胞的背景也在变化，477 在同一晶胞内切换侧格进行检验。

两项误差均通过，但已知迁移集总体响应，尚未验证未见形状或实际设计提升。478 在多步设计中比较形状与邻接均值。

[逐例预测](../../../runs/20261220/EXP-INV-476_202612201554/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-476_202612201554/verified.sha256)

[方案](../../../experiments/research/EXP-INV-476-局部形状预测增料响应.md) · [统计](../../../runs/20261220/EXP-INV-476_202612201554/metrics.json)
