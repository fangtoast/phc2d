---
title: EXP-DAT-050 PWE截断与MPB带边对照
summary: 提高截断阶数降低带边误差，但目标覆盖检出和误报仍不足。
page_type: evidence
status: draft
audience: 数据与物理代理研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-050
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 64个二值掩膜在相同81点上的PWE与MPB带边比较
dataset_scope: EXP-DAT-047的32个开发母体与32个二值变形
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-050_202611211822
---

# EXP-DAT-050 PWE截断与MPB带边对照

对同一64个二值晶胞及相同81点全BZ网格，提高PWE截断阶数可降低 B3–B4 上下带边的平均绝对差，但0.46粗覆盖的检出仍不可靠。表中真值是81点MPB采样标签，单位为 $a/\lambda$，不是密集带边真值。[逐项对照](../../../runs/20261121/EXP-DAT-050_202611211822/comparison.json)

| PWE截断阶数 | 下带边平均绝对差 | 上带边平均绝对差 | MPB粗正例 | PWE检出真阳性 | PWE粗标签误报 |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.0728 | 0.0587 | 3 | 0 | 0 |
| 3 | 0.0417 | 0.0386 | 3 | 1 | 6 |
| 4 | 0.0282 | 0.0266 | 3 | 1 | 7 |

这一批包含32个开发母体及其32个物理引导变形，样本和模型设置均用于开发，不能代表全部几何域。截断阶数4仍漏检两个MPB粗正例，并对七个MPB粗负例预测覆盖；尚不能用PWE结果代替二值晶胞的物理求解或可靠排序。带边预测比较也不证明PWE梯度与MPB梯度一致。[生成与密集复核进展](EXP-DAT-047与048-物理引导补样粗筛.md)
