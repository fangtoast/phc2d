---
title: EXP-DAT-092 B6 带边预测器对照
summary: 比较 ConvNeXt 与目标加权对频率条件选样回放的影响。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-092
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 同一开发候选池的81点 MPB 标签回放
dataset_scope: EXP-DAT-089冻结的1497个开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-092_202611220210
---

# EXP-DAT-092 B6 带边预测器对照

相同开发池、三个种子和三轮各64次查询的回放中，未加权 ConvNeXt 的目标频率粗覆盖优于此前简单 CNN 和随机基线；额外的带对或目标加权没有表现出一致收益。[逐轮对照](../../../runs/20261122/EXP-DAT-092_202611220210/comparison.json) · [原基线](EXP-DAT-089-B6频率条件选样回放.md)

| 目标 | 未加权 ConvNeXt | 带对加权 | 带对及目标加权 | 简单 CNN | 随机 |
|---|---|---|---|---|---|
| 0.65 | 12、13、13 | 12、12、12 | 12、13、12 | 9、11、7 | 4、6、3 |
| 0.67 | 9、10、10 | 8、8、9 | 8、9、10 | 6、5、5 | 2、3、2 |

每格为三个种子各自三轮共192次查询的粗覆盖数。未加权 ConvNeXt 第一轮的0.65命中为3、4、6，0.67命中为3、3、4；其首轮 B6 上下带边验证 MAE 约为0.016–0.018。该验证集来自同一开发分布，不能代替新候选域上的误差检查。

本对照在观察过 EXP-DAT-089、090 后设计，三个种子共用一个历史选样有偏的开发池；结果仅说明该回放中出现可检验信号，尚未证明独立前瞻优势或连续频率生成能力。18个 GPU 作业运行时间合计455秒，检查点保存在 N56，哈希见[检查点清单](../../../runs/20261122/EXP-DAT-092_202611220210/checkpoint_sha256.txt)。
