---
title: EXP-INV-857 位置效应叠加与极值顺序
summary: 逐波矢叠加再取极值检出开发组五次第三带峰切换，增加介质的中点误差降低，移除未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-857
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 位置效应叠加与极值顺序
dataset_scope: 855 首锚点开发组，360 个起点各两种修改方向，需三个已知频谱。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-857_202612212251
---

# 位置效应叠加与极值顺序

用近四、远四与远二十四三份实算频谱推断近二十四。293 点上，增加介质的中点平均绝对误差由先取带边的 35.07 降至先叠加的 29.23，降幅校正区间为 [1.01, 13.90]。移除由 31.12 降至 29.84，区间为 [−0.30, 3.61]。仅取四点时分别由 102.78 降到 96.94、97.73 降到 96.55。单位均为归一化频率百万分之一。剔除 215 与 315 所在两组后，293 点平均改善分别剩 3.48 与 0.33。

近远二十四点之间，第三带峰切换的五个起点是 235、237、315、215、276。共同网格上均检出，无额外误报，276 的中点误差反而上升。三个共同开隙切换例中两法均选对，另两个不满足共同开隙。暂不能将切换识别归为达标增益。

215 移除时，近减远的中心频移由 +163.93 变为 +415.82，方向始终为正。856 的反号指固定波矢与重选带边对跨步长变化的判断相反。315 增加时，近减远从 −231.93 变为 −1160.47。下一步在新组预设位置检验叠加顺序。

[逐例](../../../runs/20261221/EXP-INV-857_202612212251/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-857_202612212251/verified.sha256)

[方案](../../../experiments/research/EXP-INV-857-位置效应叠加与极值顺序.md) · [统计](../../../runs/20261221/EXP-INV-857_202612212251/metrics.json)
