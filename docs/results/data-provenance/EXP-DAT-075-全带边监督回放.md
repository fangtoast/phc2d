---
title: EXP-DAT-075 全带边监督回放
summary: 测试复用另一组已有带边标签后 B5、B6 主动选样的变化。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-075
evidence_level: surrogate_held_out
evidence_date: 2026-11-21
evidence_scope: 两个带对各三个种子的三轮既有标签回放
dataset_scope: EXP-DAT-067 开发候选的81点 MPB 粗开隙标签
validation_backend: surrogate_only
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-075_202611212300
---

# EXP-DAT-075 全带边监督回放

为每个带对复用另外512个已计算候选的带边标签后，B6 的三组模型选样均高于对应随机选样；B5 平均与随机选样相同，低于原 ConvNeXt 结果。每组依旧查询192个候选。[逐运行对照](../../../runs/20261121/EXP-DAT-075_202611212300/comparison.json)

| 带对 | 随机选样 | 原 ConvNeXt 选样 | 复用标签后选样 | 平均数：随机 / 原模型 / 复用标签 |
|---|---|---|---|---:|
| B5–B6 | 38、46、43 | 44、41、50 | 43、43、41 | 42.3 / 45.0 / 42.3 |
| B6–B7 | 50、47、50 | 49、56、51 | 58、54、59 | 49.0 / 52.0 / 57.0 |

B6 留出验证集最后一轮 ROC AUC 为0.557–0.562，B5 为0.443–0.471；固定0.5阈值时两带对均未检出正例。新增数据为已有81点标签，验证母体与候选划分保持原样且母系不跨划分。初始训练标签由128个增至640个，训练轮数不变，因此优化更新次数也增加；该对照无法单独区分数据量与更新次数的作用。额外标签具有先前的 MPB 获取成本。

三个种子共享每带对64个验证母体，且候选来自同类引导场；B6 是值得继续验证的回放信号，需不同母体和前瞻 MPB 对照。它不代表目标频率条件生成已学成。
