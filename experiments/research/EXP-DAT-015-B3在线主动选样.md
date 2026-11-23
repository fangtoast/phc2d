---
title: EXP-DAT-015 B3在线主动选样
summary: 在同一未标记候选池比较目标导向和随机选样。
page_type: plan
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-013]
---

# EXP-DAT-015 B3在线主动选样

对EXP-DAT-011的14个开发母体各生成16个周期位移结构，并生成288个独立周期场结构，构成512个无标签候选。排除EXP-DAT-013验证母体，记录母体、位移参数或独立随机种子及哈希。使用EXP-DAT-013目标导向组第三轮的三个冻结ConvNeXt预测器对候选进行带边预测。

随机组和目标组各取64个。目标组对0.46和0.49分别取16个最高预测裕量、8个最高模型分歧，再取16个随机候选。每个母体在每组最多4个，重复候选只作一次MPB计算，计入两个组各自查询数。全部唯一候选使用相同r64、9×9 BZ、十条带的真实硬像素MPB求解；比较两组逐频率粗标命中、独立母体、全带对覆盖与每次求解成本。粗标命中须经密采样才可入正式库。

结果使用同一个固定池、一个选择种子和未经硬像素MPB微调的预测器，作为在线试点。模型数据源为原生几何MPB，输入为硬掩膜，须单独报告表示差异。配置见[exp_dat_015_online_active.yaml](../../configs/research/exp_dat_015_online_active.yaml)。
