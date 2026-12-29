---
title: EXP-INV-911 频率条件扩散迁移
summary: 频率条件 DDPM 上 29 波有效命中 260/768，CNN 为 256/768，差异未定。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-911
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 三先验频率条件 DDPM 跨骨干检查
dataset_scope: 四个旧开发目标，各三个先验，每批 64 个候选
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-911_202612280242
---

# Flow 的收益能否直接迁移到 DDPM

**当前 DDPM 设置没有复现 Flow 相对 CNN 的有效率优势。** 29 波比 CNN 多 4 个有效解，差 +0.52 个百分点，配对 95% 区间 [−3.26, 4.04]。区间下界略低于 −3，连同等表现也未确认。相对无引导提高 7.55 个百分点。[配对结果](../../../runs/20261228/EXP-INV-911_202612280242/metrics.json)

|引导器|物理命中 /768|有效命中 /768|拓扑类别 / 批|中位秒 /64 个|
|---|---:|---:|---:|---:|
|无引导|232|202|6.67|11.31|
|HO-Tri|298|263|7.83|12.01|
|周期 CNN|287|256|7.33|11.72|
|29 波|288|260|7.67|11.49|

四带对有效率差依次为 +5.21、+2.08、−6.77、+1.56 个百分点。平均类别数差 +0.33，B3–B4 少 2 类。每个带对只有一个旧目标，三个先验不能覆盖更广模型差异。[逐候选记录](../../../runs/20261228/EXP-INV-911_202612280242/history.csv)

## 为什么还不能判断骨干依赖

300 步 DDPM 按进度将 Flow 第 j 步映射到 t=299−6j。四法使用相同初态与后验噪声流。按后验均值系数换算的物理单步上限为 0.55。八个引导时点上，29 波、CNN、HO-Tri 的总更新累计长度在裁剪前分别为 3.86、3.58、3.92，裁剪后为 1.46、2.00、2.26。裁剪和信噪比日程都可能影响结果。该批只检验直接迁移，没有专门调整 DDPM 的引导窗口。[裁剪统计](../../../runs/20261228/EXP-INV-911_202612280242/clipping.json) · [设计](../../../experiments/research/EXP-INV-911-频率条件扩散迁移.md)

N40 单卡 676 秒。M9 三片共 3,020 次 TE 求解，r=64、居中 9×9 网格。WSL Ubuntu meep_env [抽验 24 例](../../../runs/20261228/EXP-INV-911_202612280242/results.json)带边一致。结论保留 [906 的 Flow](EXP-INV-906-三先验旧任务比较.md) 与本页 DDPM 各自的条件。
