---
title: EXP-DAT-103 B5 独立候选粗筛
summary: 在新候选池比较固定模型的 B5 频率选样与随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-103
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集164个候选粗算，13个目标粗覆盖候选密集复核
dataset_scope: 512个新生成并筛重的 B5 开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-103_202611220400
---

# EXP-DAT-103 B5 独立候选粗筛

在新候选池上，每组各选64个结构，对粗覆盖0.64或0.66的13个不同候选密集复核后确认：0.64条件组有5个可靠覆盖0.64、随机组有1个；0.66条件组有3个可靠覆盖0.66、随机组为0。13个候选中11个稳定开隙；0.64条件组也有6个可靠覆盖0.66，频率切换效果需要更多候选池检验。这些是当前筛选流程确认的命中数；其他候选未全部密集复核，高分辨率下带边可能跨过目标频率，不应将其当作全部64个晶胞的完整密集统计。[密集复核](../../../runs/20261122/EXP-DAT-103_202611220400/dense_comparison.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-103_202611220400/coarse_summary.json)

| 选样组 | 查询 | B5 粗开隙 | 粗覆盖0.64 | 粗覆盖0.66 |
|---|---:|---:|---:|---:|
| 0.64条件 | 64 | 22 | 7 | 6 |
| 0.66条件 | 64 | 15 | 2 | 3 |
| 随机 | 64 | 16 | 1 | 2 |

512个候选来自独立母体和两种固定 PWE 引导；模型、两个条件组及随机组在本批物理标签产生前固定，三组并集164个。模型与策略是在观察 EXP-DAT-102 回放后确定的，候选池也受物理引导分布限制；该批不是生成器命中率或全域泛化验证。[选样记录](../../../runs/20261122/EXP-DAT-103_202611220400/selection/selection.json) · [实验方案](../../../experiments/research/EXP-DAT-103-B5独立候选主动选样.md)
