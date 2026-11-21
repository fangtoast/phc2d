---
title: EXP-DAT-090 B6 频率前瞻粗筛
summary: 新候选上的频率条件带边选样未超过随机频率覆盖。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-090
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集163个候选的81点 MPB
dataset_scope: 512个新母体的两个固定频率 PWE 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-090_202611220150
---

# EXP-DAT-090 B6 频率前瞻粗筛

将同一带边模型应用于新候选池后，两个频率条件组均未找到粗覆盖0.65或0.67的结构；随机组分别找到1个和3个。模型组虽然找到更多粗开隙，但没有复现历史回放中的目标频率覆盖优势。[逐候选粗算与分组](../../../runs/20261122/EXP-DAT-090_202611220150/coarse_summary.json)

| 选样组 | 查询 | B6粗开隙 | 粗覆盖0.65 | 粗覆盖0.67 |
|---|---:|---:|---:|---:|
| 0.65条件 | 64 | 17 | 0 | 0 |
| 0.67条件 | 64 | 20 | 0 | 0 |
| 随机 | 64 | 14 | 1 | 3 |

三组在查询前固定，两个条件组选出的晶胞重叠11个，三组并集163个均完成求解；512个候选与已有数据及彼此经40像素周期对齐筛查，22个与各自母体相近，无需隔离的其他匹配。[固定选样](../../../runs/20261122/EXP-DAT-090_202611220150/selection/selection.json) · [筛查](../../../runs/20261122/EXP-DAT-090_202611220150/child_near_summary.json)

随机组的4个粗覆盖候选正在密集复核；其他候选未做密集复核，不能仅据粗标签断言物理不可行。一个池的结果不能确定失效原因；本结果说明当前带边模型及频率选样组合在这一新池未兑现目标频率优势，不是对所有主动学习方法或生成器的评价。候选由0.65和0.67两种固定 PWE 引导产生，统计只适用于本候选分布。
