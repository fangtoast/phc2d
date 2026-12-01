---
title: EXP-DAT-200 带边代理回顾对照
summary: 在同一批已有 MPB 标签上复现紧凑 Global–Local 与 ConvNeXt 的带边预测、选样和计时。
page_type: plan
status: draft
audience: 正向模型与主动学习研究者
owner: fangxiao
last_reviewed: 2026-12-01
primary_layer: L3
plan_state: completed
effective_date: 2026-12-01
related_results: [EXP-DAT-188, EXP-DAT-198, EXP-DAT-200]
---

<!--
  Retrospective band-edge predictor comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-200 带边代理回顾对照

紧凑 Global–Local 直接预测九对带边时，在同一组训练样本和同一次 B4–B5 / 0.57 选样上能否达到现有 ConvNeXt 的精度与速度？本实验使用已有开发标签。归档设计时比较结果已知，结论适用于这一次回顾性诊断。[配置](../../configs/research/exp_dat_200_edge_regressor_replay.yaml) · [结果](../../docs/results/data-provenance/EXP-DAT-200-带边代理回顾对照.md)

| 项目 | 回放条件 |
|---|---|
| 数据与划分 | 从 EXP-DAT-188 原始 initial、pool、validation 各自无放回抽 384、128、128 个晶胞，只用 initial 训练。记录源行及掩膜哈希，核对与 EXP-DAT-198 的 256 个开发候选之间的完全相同掩膜。 |
| 模型与训练 | 同一 64×64 掩膜经 2×2 均值池化；三成员从头训练，一组种子、12 轮、相同 AdamW 和全带边 MSE。紧凑双支算子与原 ConvNeXt 分别输出各相邻带对的两条带边。 |
| 候选与基线 | 使用历史 DAT-198 的 B4–B5 / 0.57，同一组 64 次名额、相同目标裕量/分歧/随机配额，保留同一份均匀随机名单。两组名单在回放脚本读取物理标签前落盘。 |
| 评分与计时 | 计算上下带边 MAE、成员目标裕量的均值与粗标签裕量之间的 MAE、81 点命中和已确认密集命中下限；分别计入独立进程端到端时间与预热后三成员前向 p50/p95。 |
| 有效条件 | 校验训练池、候选与权重身份；只把已有密核的正例计为确认命中。近重复和母体族系隔离未重新核验。一组模型、一个池、一个频率支持筛选下一组实验，升级生产代理需要独立多池证据。 |

从仓库根目录在 WSL `Ubuntu/meep_env` 下复现时，将运行目录内的 `diagnose.py`、`timing_compatibility.py` 与 `fresh_process_and_compatibility.py` 复制到同一空目录，在 `PYTHONPATH=src`、`OMP_NUM_THREADS=2`、`MKL_NUM_THREADS=2`、`CUDA_VISIBLE_DEVICES=0` 下依次运行。所需训练池、候选池、历史标签与检查点均在配置和原始清单中；运行会在脚本所在位置保存新权重和名单。[本地运行目录](../../runs/20261201/EXP-DAT-200_202612012141) · [候选来源](../../docs/results/data-provenance/EXP-DAT-198-B4目标主动选样.md)
