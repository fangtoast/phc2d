---
title: EXP-DAT-093 B6 改进预测器前瞻粗筛
summary: 在上一候选池未查询部分比较 ConvNeXt 频率选样与随机选样，并复核粗覆盖候选。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-093
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集156个候选的81点 MPB
dataset_scope: EXP-DAT-090池中先前未查询的349个晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-093_202611220220
---

# EXP-DAT-093 B6 改进预测器前瞻粗筛

固定 ConvNeXt 后，在上一轮未查询的349个候选中，每组查询64个：针对0.65和0.67的条件组分别有5个和3个候选经密集复核可靠覆盖对应频率，随机组分别有1个和0个。13个不同粗覆盖候选中有12个复核后仍稳定开隙。[密集复核](../../../runs/20261122/EXP-DAT-093_202611220220/dense_comparison.json)[逐候选粗算](../../../runs/20261122/EXP-DAT-093_202611220220/coarse_summary.json)

| 选样组 | 查询 | B6粗开隙 | 粗覆盖0.65 | 粗覆盖0.67 |
|---|---:|---:|---:|---:|
| 0.65条件 | 64 | 22 | 7 | 2 |
| 0.67条件 | 64 | 16 | 1 | 4 |
| 随机 | 64 | 20 | 3 | 1 |

三组查询前固定，并集156个；对13个不同粗覆盖候选完成密集复核。其余粗筛未覆盖候选未做密集复核，上述组间比较以这项预先规定的两阶段筛选为准。候选来自上一前瞻池尚未查询的部分，该剩余池受到旧选样规则的条件偏置，模型又是在看到此前失败后选定；因此这是有限的前瞻信号，不能等同于全新盲测或生成器命中率。[固定选样](../../../runs/20261122/EXP-DAT-093_202611220220/selection/selection.json)

在本轮新查询的同一156个晶胞上，简单 CNN 的 B6 下、上带边 MAE 为0.0327、0.0218，ConvNeXt 为0.0163、0.0138；两模型预测均先于本轮 MPB 冻结。这组晶胞由本轮选样产生，并非对349个剩余候选的随机总体误差估计。[本轮配对误差](../../../runs/20261122/EXP-DAT-093_202611220220/prospective_prediction_diagnostics.json)

另在 EXP-DAT-090 已查询的同一163个晶胞上做事后诊断：简单 CNN 的 B6 下、上带边 MAE 为0.0440、0.0342，ConvNeXt 为0.0160、0.0128。此处样本已用于观察前一模型失败，属于事后共同样本比较，不是独立前瞻性能。[配对误差](../../../runs/20261122/EXP-DAT-093_202611220220/paired_prediction_diagnostics.json)
