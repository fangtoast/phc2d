---
title: EXP-INV-036 B8 纯噪声采样轨迹诊断
summary: 主组在 t=224 已有确认开隙样本，目标 0.80 仍落在隙外。三组 t=19 与终点掩膜逐张相同。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-05
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-036
evidence_level: solver_replay
evidence_date: 2026-12-05
evidence_scope: 三组各 64 条共享噪声轨迹，八个保存时点及 22 条密集复核配对记录
dataset_scope: EXP-DAT-195/v51 和种子 20262381 的冻结频率检查点
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261205/EXP-INV-036_202612050938
---

<!--
  Record the frozen B8 pure-noise trajectory diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-036 B8 纯噪声采样轨迹诊断

**B8–B9 / 0.80 在 `t=224` 已出现一个确认开隙样本，带隙上沿为 0.79715，低于目标。** 同一噪声编号在 `t=99` 的 0.80 覆盖仍未判定，`t=59` 确认未命中。22 个密集复核配对中，主组没有出现满足两端数值门的可确认转变，未达到同一窗口三条轨迹重复的门槛。结论适用于一个检查点和一批 64 个共享噪声编号。[实验规格](../../../experiments/research/EXP-INV-036-B8纯噪声采样轨迹.md) · [密集配对表](../../../runs/20261205/EXP-INV-036_202612050938/dense_pairs.csv)

## 判断早期形成与末段变化

三组各 64 张终点掩膜共 192/192 与历史编号逐张一致，连续输出也逐值一致。全部终点复用原密集 MPB，同一批内 B8–B9 / 0.80 的 64 个终点确认开隙 10 个、确认闭合 48 个、开隙状态未判定 6 个，目标确认覆盖为 0 个。B8–B9 / 0.76 和 B3–B4 / 0.49 的目标确认覆盖分别为 0/64 和 15/64。

三组的 `t=19` 干净预测硬掩膜均与各自 64 张终点逐张一致。主组被粗筛标记为 `t=19→0` 疑似闭合的三对也都是相同掩膜。主组粗算的 17 个开隙掩膜与终点密算的 10 个确认开隙，反映同一组几何在粗密协议和数值门下的读数差异。

主组在 `t=224` 有 14/64 张掩膜被 81 点粗筛判为开隙，覆盖计数为零。密集复核其中三个早期样本，在相同噪声编号 2、4、7 上比较三组。三组这九个 `t=299` 波矢复算均未通过数值门，所以 **`t=224` 是最早得到确认开隙的已复核时点**，具体形成区间仍未判定。[分时点计数](../../../runs/20261205/EXP-INV-036_202612050938/by_timestep.csv) · [阶段掩膜同一性](../../../runs/20261205/EXP-INV-036_202612050938/terminal_identity_counts.csv) · [轨迹曲线](../../../runs/20261205/EXP-INV-036_202612050938/figures/trajectory.pdf)

| 请求 | t=224 密集确认开隙 | t=224 密集确认覆盖 |
| --- | ---: | ---: |
| B8–B9 / 0.80 | 1/3 | 0/3 |
| B8–B9 / 0.76 | 1/3 | 0/3 |
| B3–B4 / 0.49 | 3/3 | 2/3 |

主组噪声编号 2 在 `t=99` 是各保存时点唯一一次 0.80 粗筛覆盖，经密算仍确认开隙。目标裕量为 0.000056，低于 0.000234 的数值不确定度。`t=59` 确认未命中目标，开隙状态仍未判定。这条轨迹的脱靶和闭合均未得到确认。[逐候选带边](../../../runs/20261205/EXP-INV-036_202612050938/dense_candidates.csv) · [代表晶胞与带边](../../../runs/20261205/EXP-INV-036_202612050938/figures/representative_cells.pdf)

## 验收与资源账目

81 点粗筛记录 1,408 个掩膜出现位置，去重后求解 1,283 张。密集复核有 22 条配对记录，其中 B3 阳性对照复用了一组配对。新增频谱为 22 组，M9 算 21 组、WSL Ubuntu `meep_env` 算 1 组，其他掩膜复用原频谱。WSL 的两个独立网格并行求解，后续经授权复用，网格身份及频谱哈希已核验。[验收记录](../../../runs/20261205/EXP-INV-036_202612050938/acceptance.json) · [WSL 网格校验](../../../runs/20261205/EXP-INV-036_202612050938/wsl/verified_precomputed_grids.json)

| 环节 | M9 预留 CPU 小时 | M9 实际分配 CPU 小时 |
| --- | ---: | ---: |
| 81 点粗算，14 个分片 × 12 个工作进程 | 33.60 | 5.73 |
| 首次密集提交 | 36.00 | 0.27 |
| 授权后密集重提，4 个分片 × 6 个工作进程 | 36.00 | 11.12 |
| 累计实际分配 |  | 17.12 |

首次 M9 密集分片因工作脚本路径错误在求解前退出，经授权修正和重提后完成。WSL 收尾首次因顶层身份缺失退出，经授权补齐身份后复用已完成网格。两项均记录为程序退出。采样耗费 0.0685 GPU 卡时，WSL 分配量按工作进程数乘运行时间保守计入至多 1.18 CPU 小时，新增训练为零。[算力账目](../../../runs/20261205/EXP-INV-036_202612050938/costs.json)

后续若继续诊断，优先检查已开隙轨迹于 `t=224→99` 如何逼近 0.80，以及能否留下可确认的目标裕量。纯噪声交付保留每批 64 个候选、B2–B3 与 B3–B4 回退检查及八个封存频率。[逆向路线图](../../inverse/planning/README.md#generative-design)
