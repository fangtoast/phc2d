---
title: EXP-DAT-074 周期卷积选样回放
summary: 在相同开隙标签与查询预算下比较周期卷积、ConvNeXt 和随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-074
evidence_level: surrogate_held_out
evidence_date: 2026-11-21
evidence_scope: 两个带对各三个种子的三轮既有标签回放
dataset_scope: EXP-DAT-067 开发候选的81点 MPB 粗开隙标签
validation_backend: surrogate_only
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-074_202611212250
---

# EXP-DAT-074 周期卷积选样回放

在相同冻结数据、三个种子及每种策略累计192次查询下，周期卷积模型未超过随机选样，也低于现有 ConvNeXt 选样。[逐运行对照](../../../runs/20261121/EXP-DAT-074_202611212250/comparison.json)

| 带对 | 随机选样粗开隙数 | ConvNeXt 选样粗开隙数 | 周期卷积选样粗开隙数 | 平均数：随机 / ConvNeXt / 周期卷积 |
|---|---|---|---|---:|
| B5–B6 | 38、46、43 | 44、41、50 | 42、38、39 | 42.3 / 45.0 / 39.7 |
| B6–B7 | 50、47、50 | 49、56、51 | 40、42、50 | 49.0 / 52.0 / 44.0 |

最后一轮周期卷积在留出验证集上的 ROC AUC，B5 三个种子均为0.497，B6 为0.434–0.502；阈值0.5下没有检出正例。预测值均有限且并非完全相同，但低于0.5。验证集每带对64个母体，B5只有6个正例；结果不足以判定模型在其他分布上也无效。该回放不证明目标频率命中或生成模型性能。下一步应优先增加可区分母体和真实标签，并保留不同候选来源的独立前瞻对照。
