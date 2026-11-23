---
title: EXP-DAT-098 B1 多频率粗筛
summary: 四个固定引导频率的 B1 独立候选首轮 MPB 结果。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-098
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1008个候选的81点 MPB及124个粗开隙候选密集复核
dataset_scope: 四个固定 PWE 频率引导的独立开发母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-098_202611220310
---

# EXP-DAT-098 B1 多频率粗筛

生成1024个候选，近重复筛查隔离16个后，对剩余1008个做81点 MPB；其中124个 B1–B2 粗开隙，密集复核后46个稳定开隙，其中6个可靠覆盖各自引导频率。[密集复核](../../../runs/20261122/EXP-DAT-098_202611220310/dense_comparison.json)[粗筛结果](../../../runs/20261122/EXP-DAT-098_202611220310/coarse_summary.json)

| 引导频率 | 筛重后候选 | 粗开隙 | 粗覆盖本组频率 | 稳定开隙 | 可靠覆盖本组频率 |
|---|---:|---:|---:|---:|---:|
| 0.27 | 256 | 32 | 6 | 15 | 4 |
| 0.29 | 256 | 33 | 1 | 9 | 1 |
| 0.31 | 256 | 30 | 3 | 14 | 1 |
| 0.33 | 240 | 29 | 0 | 8 | 0 |

16个隔离候选全部来自0.33组，其中有退化为全空气或近全空气的结构。共980个候选与其各自母体在40像素阈值内接近，其中978个像素完全相同。以0.29组为例，有限 PWE 代理的平均中点误差从母体的0.07884降至软结构的0.00003，但二值化后回到0.07884；这表明软结构的改善没有转化为二值形状的改善，具体原因仍需对照。[二值化诊断](../../../runs/20261122/EXP-DAT-098_202611220310/hard_projection_diagnostics.json) · [筛重诊断](../../../runs/20261122/EXP-DAT-098_202611220310/near_frequency_diagnostics.json)

频率选择基于当前开发样本的中点分布，0.33粗覆盖为零不能证明该频率不可能实现。[实验方案](../../../experiments/research/EXP-DAT-098-B1多频率独立场补样.md)
