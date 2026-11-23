---
title: EXP-DAT-050 PWE带边截断校准
summary: 对相同二值晶胞比较不同平面波截断阶数与MPB带边。
page_type: plan
status: draft
audience: 数据与物理代理研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-047]
---

# EXP-DAT-050 PWE带边截断校准

对 EXP-DAT-047 的32个原始二值母体及其32个引导后二值晶胞，在与MPB相同的9×9全BZ波矢上分别计算截断阶数2、3、4的 B3–B4 平面波带边。固定几何和波矢，比较上下带边的平均及中位绝对差、0.46覆盖的真阳性与误报；既有81点MPB是比较标签，而非密集带边真值。[配置](../../configs/research/exp_dat_050_pwe_cutoff_calibration.yaml)

这些样本为开发侧、非独立测试，PWE即使拟合更好也不能代替MPB密集复核；数值带交叉和有限k采样会影响边缘判定。此对照只验证带边预测，不证明PWE梯度与MPB梯度一致。
