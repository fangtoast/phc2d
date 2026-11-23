---
title: EXP-DAT-049 B3目标频率切换试点
summary: 将物理引导目标切换到0.49并验证新独立场的二值MPB结果。
page_type: plan
status: draft
audience: 数据与物理逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-047, EXP-DAT-048]
---

# EXP-DAT-049 B3目标频率切换试点

复用 EXP-DAT-047 与 048 的平面波优化设置，将 B3–B4 目标由0.46改为0.49。从 EXP-DAT-043 未参与前两批的开发场中用新随机种子选择128个母体，四批并行生成二值候选。排除已知周期等价掩膜并检查与冻结验证、测试组的近重复后，全部有效候选按81点全BZ十带 MPB求解，粗筛覆盖0.49的结构再经密集采样和分辨率复核。[配置](../../configs/research/exp_dat_049_b3_pwe_049.yaml)

报告配对母体及变形的粗命中、密集可靠命中、PWE与MPB差异。该实验以优化器直接指定频率，不是一个学习连续频率条件的生成模型；不同随机种子也不能自动证明拓扑独立。
