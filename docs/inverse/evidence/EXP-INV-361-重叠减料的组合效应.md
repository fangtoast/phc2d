---
title: EXP-INV-361 重叠减料的组合效应
summary: 九对中四对加入相同减料区后升频排序翻转，起点 29 的组合项差为 0.002070。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-361
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 重叠减料的组合效应
dataset_scope: 360 的九对重叠减料，54 个四点 FEM 结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-361_202612200633
---

# 重叠减料的组合效应

起点 29 第五步两种方案都去掉 18 个相同像素，各自再去掉 46 个不同像素。仅减各自独有区时，三圈选址比仅能量选址多升频 0.000130。两侧再减去同一块共同区，差扩大到 0.002200。M 点第四带和四点重选上带边给出相同差值。

| M 点第四带 | 三圈选址 | 仅能量选址 |
|---|---:|---:|
| 单独去共同区的升频 | 0.002937 | 0.002937 |
| 先去独有区后再去共同区的额外升频 | 0.003915 | 0.001845 |
| 两块一起改相对于单项相加的偏差 | +0.000979 | −0.001091 |

两侧组合项之差 0.002070，约为总差的 94%。这衡量单独减料的线性叠加遗漏了多少差异。[360](EXP-INV-360-减料路径场重分布.md) 的 65.3% 衡量同步修改过程中共同区的积分份额，两者回答不同问题。

九对里，加入共同区后上带边升幅的排序翻转 4 次，组合项差绝对值大于独有区单独频移差的有 8 对。带宽排序没有翻转，只有 2 对的组合项差占优。单看先去独有区后共同区的原位场能量，9 对中 8 对指向最终上带边升幅更大的一侧。这需要额外求解，仍要在未按重叠筛选的新配对中检验。

M9 作业 8838996 使用 9 核 52 秒。WSL 复核六种掩膜、频率方向、M 点端点及差分恒等式。九对包括一个事后重点案例和八对开发样本。下一步预先生成重叠动作，检验按局部几何与原场预测组合项能否改善选址。

[方案](../../../experiments/research/EXP-INV-361-重叠减料的组合效应.md) · [分解](../../../runs/20261220/EXP-INV-361_202612200633/effects.csv) · [核验](../../../runs/20261220/EXP-INV-361_202612200633/verified.sha256)
