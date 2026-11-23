---
title: EXP-DAT-100 B1 二值前向对照
summary: 比较同一批母体的软前向与二值前向 MPB 粗算。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-100
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 32个配对母体，两组新方法及相同协议的81点 MPB
dataset_scope: EXP-DAT-098 的0.29组固定母体分片
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-100_202611220330
---

# EXP-DAT-100 B1 二值前向对照

在同一32个母体上，二值前向直通估计没有改善 B1 的 MPB 粗开隙或0.29覆盖。惩罚0.05的二值前向组有2个粗开隙，惩罚100组有1个；母体和软前向0.05基线均为4个，所有组的目标粗覆盖均为0个。[MPB配对结果](../../../runs/20261122/EXP-DAT-100_202611220330/comparison.json)

| 设置 | 样本 | B1 粗开隙 | 粗覆盖0.29 | 平均有符号带隙 |
|---|---:|---:|---:|---:|
| 母体 | 32 | 4 | 0 | -0.01921 |
| 软前向，惩罚0.05 | 32 | 4 | 0 | -0.01921 |
| 软前向，惩罚100 | 32 | 3 | 0 | -0.01894 |
| 二值前向，惩罚0.05 | 32 | 2 | 0 | -0.02708 |
| 二值前向，惩罚100 | 32 | 1 | 0 | -0.02148 |

二值前向0.05组的变化像素数中位数为2718.5，但有限 PWE 硬带边中点的平均目标误差仍有0.00585；实际 MPB 没有显示相应优势。新生成掩膜与前次计算按像素去重，复用了已有结果并对45个新掩膜执行相同协议。该对照规模为单批32个母体，81点粗算不能替代密集复核，也不排除其他参数和形状生成方式有效。[代理诊断](../../../runs/20261122/EXP-DAT-100_202611220330/proxy_diagnostics.json) · [配对映射](../../../runs/20261122/EXP-DAT-100_202611220330/mapping.json) · [实验方案](../../../experiments/research/EXP-DAT-100-B1二值前向对照.md)
