---
title: EXP-INV-062 B8 中心梯度正反扰动
summary: 五对可分辨扰动均同向，三个种子均有可分辨的目标裕量改善。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-062
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 三种子六个母本、十二张正反扰动及一次 WSL 独立复核
dataset_scope: EXP-INV-058 和 EXP-INV-059 的确认开隙未命中输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-062_202612100442
---

<!--
  Record signed center-gradient perturbation replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-062 B8 中心梯度正反扰动

**六对正反扰动中，五对通过数值门且中点变化可分辨，五对均与代理方向一致；三个训练种子均出现朝目标扰动使裕量改善超过不确定度的案例，达到纯噪声引导小试的预设条件。** 剩余一对未通过数值门，不计方向成功。十二张新掩膜各改变母本的八个周期边界像素，母本频谱按哈希复用。[冻结规格](../../../experiments/research/EXP-INV-062-B8中心梯度正反扰动.md) · [逐候选带边](../../../runs/20261210/EXP-INV-062_202612100442/candidate_results.csv)

| 训练种子 | 目标在母本带隙位置 | 正向减反向中点变化 | 两端不确定度之和 | 可分辨且同向 | 朝目标裕量改善 |
| --- | --- | ---: | ---: | --- | --- |
| 20262381 | 下方 | −0.012763 | 0.001025 | 未判定 | 是 |
| 20262381 | 上方 | 0.010841 | 0.000960 | 是 | 否 |
| 20262382 | 下方 | −0.006821 | 0.000732 | 是 | 是 |
| 20262382 | 上方 | 0.008548 | 0.000548 | 是 | 是 |
| 20262383 | 下方 | −0.008460 | 0.000564 | 是 | 是 |
| 20262383 | 上方 | 0.008604 | 0.000481 | 是 | 是 |

两个朝目标扰动经远端确认覆盖 0.76：20262381 的编号 43 和 20262382 的编号 14。另有朝目标扰动的带隙未判定或没有覆盖；中点移动不保证带隙保持或覆盖。此处是对已有晶胞的局部操作，不能计作纯噪声交付。[成对结果](../../../runs/20261210/EXP-INV-062_202612100442/results.json)

20262383 / 0.80 编号 51 的朝目标扰动经 WSL Ubuntu `meep_env` 复核，带边与远端逐值一致，仍确认未覆盖。远端预留 25.33 分配 CPU 小时、WSL 预留 4 小时，实际共约 12.58 分配 CPU 小时及 0.0101 GPU 卡时。[独立复核](../../../runs/20261210/EXP-INV-062_202612100442/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-062_202612100442/costs.json)

下一步将有限边界中心引导用于纯噪声输出，配对同一批噪声及既有宽度引导，比较两目标真实带边和保守命中收益。代理重算只能决定是否保留操作，不能替代 MPB 验收。
