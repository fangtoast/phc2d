---
title: EXP-INV-557 原掩膜补点辨别带边跳变
summary: 原掩膜补点后跨区跳变从 16 对降至零，仍保留同向位移，550 开隙符号与 MPB 一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-557
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原掩膜补点辨别带边跳变
dataset_scope: 553、550、556 共 272 项，补充矩形网格与三轮峰值加密
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-557_202612202115
---

# 原掩膜补点辨别带边跳变

553 交互分支的 16 对 AD、AB 原掩膜补点后，第三带峰纵坐标分别在 0.2900–0.30625 和 0.27125–0.27750。没有一对再满足远区到近区的判据。16 对的纵坐标均降低，幅度为 0.01750–0.02875，平均 0.02227。粗测点夸大了位置变化，现有终点对照不能判定过程中是否发生模态交换。

556 同形对照也没有满足两区切换的配对。事后逐背景比较带宽，第 7 行目标位置在两个分支各 16 个背景中均高于其余三处。两分支目标位置平均宽度仍为 −0.000195 和 −0.000333。四个位置来自同一母系，未验证跨母系选址。

550 跟踪组 59410 两分支补点后宽度为 0.001302、0.001467，仍为正。全部 16 项符号与 551 一致。19,832 组重复位置的两带频率完全复现。校验程序原按双带边每轮 18 点读取，已按本轮单峰九点修正并重验，原始频谱未变。下一步固定补点后的峰位，独立检验联合频移。

[逐例](../../../runs/20261220/EXP-INV-557_202612202115/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-557_202612202115/verified.sha256)

[方案](../../../experiments/research/EXP-INV-557-原掩膜补点辨别带边跳变.md) · [统计](../../../runs/20261220/EXP-INV-557_202612202115/metrics.json)
