---
title: EXP-DAT-015 B3主动搜索试点
summary: 同一512晶胞候选池中，目标选样与随机选样各查询64个的B3粗标结果。
page_type: evidence
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-015
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 单种子在线选样，125个唯一硬掩膜的81点M9 MPB
dataset_scope: 14个开发母体的周期变形和独立周期场
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-015_202611211620
---

# EXP-DAT-015 B3主动搜索试点

在固定的512个候选中，随机组和目标导向组各查询64个硬掩膜。B3–B4 / 0.49 的81点粗标分别找到 **2个、6个**命中，来自 **1个、3个**母体。0.46 两组均为零。两组重叠3个结构，实际求解125个唯一晶胞，125个均得到频谱。[机器汇总](../../../runs/20261121/EXP-DAT-015_202611211620/results.json)

| 策略 | 查询数 | 0.46粗标命中 | 0.49粗标命中 | 0.49母体数 | worker求解累计时间 |
|---|---:|---:|---:|---:|---:|
| 随机 | 64 | 0 | 2 | 1 | 723.45 秒 |
| 目标裕量、模型分歧及随机探索 | 64 | 0 | 6 | 3 | 712.85 秒 |

预测器来自EXP-DAT-013的目标组，先在WSL对无标签候选评分，再由M9运行MPB。选样使用三个模型的边界预测，每组限制同一母体最多4个，物理重叠只算一次，各组按各自64次查询比较。输入候选、选样映射和源频谱哈希记录在[运行目录](../../../runs/20261121/EXP-DAT-015_202611211620/)。

此前对60个已求解开发候选的诊断显示，预测器对周期偏移和位移结构的B3上下带边平均误差约0.04，目标裕量排序与真实值的相关系数约0.95–0.97。这些候选与预测器开发数据存在母体关联，误差和排序只作开发诊断。[诊断数据](../../../runs/20261121/EXP-DAT-013_202611211550/outcomes/target/b3_hard_pixel_development_diagnostic.json)

本结果来自一个候选池和一个选样种子，81点命中尚待加密采样和空间分辨率复核。下一步复核8个唯一粗标命中，补充独立母体与不同选样种子的同成本对照，同时继续搜索0.46。
