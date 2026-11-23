---
title: EXP-DAT-071 B5 与 B6 主动选样回放
summary: 比较稀缺带对粗开隙的三轮模型选样与随机选样。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-071
evidence_level: surrogate_held_out
evidence_date: 2026-11-21
evidence_scope: 两个带对各三组种子的三轮既有标签回放
dataset_scope: EXP-DAT-067 开发候选的81点 MPB 粗开隙标签
validation_backend: surrogate_only
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-071_202611212200
---

# EXP-DAT-071 B5 与 B6 主动选样回放

每个策略累计查询192个候选，三组种子得到的粗开隙数如下。模型选样的平均数略高，但差距小，且各运行最后一轮在留出验证母体上均没有以0.5阈值检出正例。[逐运行结果](../../../runs/20261121/EXP-DAT-071_202611212200/comparison.json)

| 带对 | 随机选样：三个种子 | 模型选样：三个种子 | 平均数：随机 / 模型 |
|---|---|---|---:|
| B5–B6 | 38、46、43 | 44、41、50 | 42.3 / 45.0 |
| B6–B7 | 50、47、50 | 49、56、51 | 49.0 / 52.0 |

验证集各64个不同开发母体，B5有6个粗开隙正例、B6有18个。上述零检出是固定阈值结果，不能单独否定分数排序能力；但当前结果也不足以支持稳定优势。数据来自同类引导随机场，且是已知81点标签的回放，不是新母体的前瞻 MPB 查询，不代表目标频率命中或密集可靠开隙。

事后检查最后一轮的留出验证排序，模型选样三个种子的 ROC AUC 在 B5 为0.388–0.555、B6 为0.506–0.577；随机选样训练出的模型分别为0.511–0.532和0.429–0.568。0.5相当于随机排序。这些种子共享同一小验证集，尤其 B5 只有6个正例，数值波动大；结果提示排序优势也未得到可靠证明。[逐运行排序结果](../../../runs/20261121/EXP-DAT-071_202611212200/held_out_ranking.json)
