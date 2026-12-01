---
title: EXP-FWD-034 指定带边损失试点
summary: K5 Binary 单种子验证中，B4–B5 目标裕量 MAE 降低 18.63%，两组均漏掉全部 6 个覆盖 0.57 的晶胞。
page_type: evidence
status: draft
audience: 正向模型和逆向设计研究者
owner: fangtoast
last_reviewed: 2026-12-01
evidence_date: 2026-12-01
evidence_scope: 单种子紧凑 Global–Local 的配对 validation-only 带边误差筛选
dataset_scope: K5 Binary 10k 原始 9×9 波矢网格，256 个嵌套训练样本和 1000 个原始验证样本
evidence_level: surrogate_held_out
evidence_status: pilot
validation_backend: surrogate_only
reading_time: 3 minutes
primary_layer: L3
source_artifacts:
  - runs/20261201/EXP-FWD-034_202612012145/comparison.json
  - runs/20261201/EXP-FWD-034_202612012145/ranking_diagnostics.json
  - runs/20261201/EXP-FWD-034_202612012145/mse/metrics.json
  - runs/20261201/EXP-FWD-034_202612012145/edge/metrics.json
---

<!--
  Compact Global–Local target band-edge supervision pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-FWD-034 指定带边损失试点

**B4–B5 带边辅助损失将频率 0.57 的平均裕量误差降低了 18.63%，但仍漏掉验证集中全部 6 个覆盖该频率的晶胞。** 三项预定误差条件均达到，值得放大样本量和种子数继续检验。按正裕量直接筛选时，两个模型都没有选出候选。[实验协议](../../../experiments/research/EXP-FWD-034-指定带边损失试点.md)

| K5 Binary 原始验证集，1,000 个晶胞 | 整谱 MSE | 整谱 MSE + 带边 Smooth L1 | 相对变化 |
|---|---:|---:|---:|
| B4 最高频率 MAE | 0.057044 | 0.055185 | −3.26% |
| B5 最低频率 MAE | 0.059041 | 0.049640 | −15.92% |
| 目标频率裕量 MAE | 0.050451 | 0.041050 | **−18.63%** |
| B2–B10 整谱 MRE | 10.8772% | 11.0140% | +1.26% |
| 真阳性 / 漏报 / 误报 / 真阴性 | 0 / 6 / 0 / 994 | 0 / 6 / 0 / 994 | 相同 |

带边和裕量使用归一化频率单位。带边由文件中原有 9 × 9 波矢网格的极值给出。在 1,000 个验证晶胞中，61 个有正宽度的 B4–B5 采样带隙，其中 6 个覆盖 0.57。两侧误差均下降，裕量 MAE 的降幅超过预定 5%，整谱 MRE 的相对回退低于预定上限 5%。

两个模型均为 25,322 个参数的紧凑 Global–Local。相同的 256 个训练晶胞、seed 0、80 次更新和 20 个 epoch 下，两组都选中第 20 轮权重。WSL Ubuntu `meep_env` 的 RTX 5090 上，batch 32 完成一次 1,000 样本验证分别用时 0.962 秒与 0.671 秒，折合约 1,040 与 1,490 晶胞/秒。该计时包含数据传输和指标计算。两组前向架构相同，此处的单次计时用于估算候选打分吞吐。

## 事后诊断：排序和绝对带边

将原验证集按预测裕量从大到小排序，MSE 的 6 个正例位于第 **480、490、526、553、570、598** 名，带边损失的 6 个正例位于第 **39、42、142、184、198、210** 名。若只取前 64 个晶胞，采样标签中的命中由 **0/64 增至 2/64**。该诊断在训练结束后对原有两份权重执行，逐样本带边重算得到的三项总体 MAE 与原生指标一致。

| 平均有符号偏差（预测减标签） | MSE 下带边 | MSE 上带边 | 带边损失下带边 | 带边损失上带边 |
|---|---:|---:|---:|---:|
| 覆盖 0.57 的 6 个验证晶胞 | −0.03114 | **−0.09482** | −0.02482 | **−0.09355** |
| 其余 994 个验证晶胞 | +0.02353 | +0.00445 | +0.02625 | −0.00678 |

带边损失提高了这 6 个正例的相对名次，但它们的 B5 最低频率平均仍低估约 0.094，按正裕量筛选时全部落选。256 个训练样本中共有 16 个 B4–B5 采样带隙为正宽度，仅 2 个覆盖 0.57。下一步应在独立候选池和相同预算下与 ConvNeXt 比较前 K 名命中，再用相同密集 MPB 协议复核。当前证据来自选择 checkpoint 的验证集。

本机原始证据位于 `runs/20261201/EXP-FWD-034_202612012145/`。`comparison.json` 保存数据 SHA、两组 split、解析配置唯一差异、权重与源文件哈希及预定判据。`mse/`、`edge/` 各含逐 epoch 训练记录、指标和 `model.pt`。`diagnose_ranking.py` 可以重算 `ranking_diagnostics.json` 和逐晶胞的 `validation_rankings.csv`。较早一组的 GPU 枚举顺序不同，实际使用 RTX 4060，独立保留在 `EXP-FWD-034_202612012143`，本页采用设备名已核实的 5090 配对结果。
