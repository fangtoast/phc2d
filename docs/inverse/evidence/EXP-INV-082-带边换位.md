---
title: EXP-INV-082 带边换位
summary: 在 1,042 对开发样本中，把旧极值点扩大至近极值集合后，方向翻转仍有 16 对。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-13
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-082
evidence_level: solver_replay
evidence_date: 2026-12-13
evidence_scope: EXP-INV-081 周期形变的共同波矢回顾
dataset_scope: EXP-INV-081 周期形变的共同波矢回顾
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/从几何编辑到可控逆向设计.md
planning_sync: completed
source_artifacts:
  - runs/20261213/EXP-INV-082_202612132214
---

# 带边换位

**在 1,042 对开发样本中，把旧极值点扩大至近极值集合后，方向翻转仍有 16 对。**

在 2,076 个共同波矢上已知子体频率时，缩小搜索集合天然使裕量持平或高估。下表统计高估超过阈值、以及旧位置预测改善而全部共同点显示下降且两侧均超过阈值的记录。

| 阈值 | 旧位置高估 | 近极值集合高估 | 旧位置翻转 | 近极值集合翻转 |
|---|---:|---:|---:|---:|
| 0.0005 | 133 | 78 | 22 | 16 |
| 0.001 | 94 | 62 | 14 | 10 |

近极值集合取距母体对应极值 0.0005 以内的位置。B8 的 99 对中有 36 对旧位置高估超过 0.0005。全表包含 56 对掩膜不变的记录，原始 1,088 对中另有 46 对缺少可靠双端标签。上述阈值用于描述搜索偏差。编辑决策需在未知子谱时另外验证。

另用冻结的 81 点代理检查 853 个密集谱变化超过双端误差之和的样本。正向差分、梯度和恒预测恶化的方向准确率分别为 64.13%、52.99% 和 69.75%。该集合跨开发划分，反映历史形变的方向不平衡。[迁移诊断](../../../runs/20261213/EXP-INV-082_202612132214/proxy.json)

下一步对同一预测谱切换极值搜索范围，分离网络误差和搜索误差。[逐对表](../../../runs/20261213/EXP-INV-082_202612132214/all_edit_pairs.csv)

[汇总证据](../../../runs/20261213/EXP-INV-082_202612132214/metrics.json) · [研究路线](../planning/从几何编辑到可控逆向设计.md)


[诊断协议](../../../experiments/research/EXP-INV-082-带边换位.md)
