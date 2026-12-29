---
title: EXP-INV-581 开隙误判的共同峰谷归因
summary: 17 个起点上 56 次误判都由第三带峰造成，其中 45 次为峰值次序翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-581
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 开隙误判的共同峰谷归因
dataset_scope: 579 的 97 个起点及四种设计，192 FEM 共同测点诊断
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-581_202612202244
---

# 开隙误判的共同峰谷归因

四种方案在原峰谷各有 37 个正宽，交换五个掩膜的峰谷测点后仅有 24、22、23、23 个，与 579 重搜一致。56 次误判分布在 17 个起点，平均损失 0.005151，全部来自第三带峰。11 次在原样已有更高点，45 次在修改后才反超。四种设计共享起点，次数不能视作独立样本。

事后拆分这 45 次翻转，涉及 14 个起点。原峰位置频率全部下降，平均降 0.003933。竞争位置有 39 次升高，平均变化按全部 45 次计为 +0.002848。竞争位置从平均落后 0.001785 变为领先 0.004995。只压低原峰可能放大两处的相对变化，下一步用原样可得信息同时控制多个竞争位置，再独立搜索终点。该结果只判定采样位置次序，不能据此识别模态或锁定致因几何。

[逐例](../../../runs/20261220/EXP-INV-581_202612202244/contrast.csv) · [变化分解](../../../runs/20261220/EXP-INV-581_202612202244/movement.csv) · [核验](../../../runs/20261220/EXP-INV-581_202612202244/verified.sha256)

[方案](../../../experiments/research/EXP-INV-581-开隙误判的共同峰谷归因.md) · [统计](../../../runs/20261220/EXP-INV-581_202612202244/metrics.json)
