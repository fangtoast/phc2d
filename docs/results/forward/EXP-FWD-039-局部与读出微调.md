---
title: EXP-FWD-039 局部与读出微调
summary: 同一强 K5 全谱模型在 v51 上微调局部与读出比仅改读出更准确，同时超出 K5 整谱回退门。
page_type: evidence
status: draft
audience: 正向代理和逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-02
evidence_date: 2026-12-02
evidence_scope: 同一冻结 v51 开发及验证批次的配对更新范围试点，另以原 K5 验证检查整谱回退
dataset_scope: v51 可核验 periodic_field 十带子集，256 个开发、79 个验证晶胞；原 K5 验证 1000
evidence_level: surrogate_held_out
evidence_status: pilot
validation_backend: surrogate_only
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-039
source_artifacts:
  - runs/20261201/EXP-FWD-039_202612012358/update_scope/metrics.json
  - runs/20261201/EXP-FWD-039_202612012358/update_scope/results.json
  - runs/20261201/EXP-FWD-039_202612012358/update_scope/run.meta.json
---

# EXP-FWD-039 局部与读出微调

**在可核验的 v51 周期场验证子集上，同时微调局部卷积与最终谱投影，将 B4–B5 / 0.57 裕量 MAE 从仅调投影的 0.01292 降到 0.00802。原 K5 验证集的整谱误差较未改模型上升 64.6%，超过预设 5% 上限。** 只调局部分支的 v51 裕量 MAE 为 0.00971，K5 整谱相对回退 51.0%。本轮选取固定第 80 步，两种更新范围都未过采用门。[主试点](EXP-FWD-039-v51读出层适配.md) · [新增两组指标](../../../runs/20261201/EXP-FWD-039_202612012358/update_scope/metrics.json)

| 更新范围及目标 | 可训练参数 | v51 下边 / 上边 MAE | v51 裕量 MAE | v51 正裕量 TP / FP / FN | v51 前16 / 前64命中 | K5 B2–10 MRE |
|---|---:|---:|---:|---:|---:|---:|
| 原始 K5 权重 | 0 | 0.01155 / 0.01527 | 0.01220 | 0 / 0 / 1 | 1 / 1 | 0.5628% |
| 最终投影，整谱 MSE | 52,650 | 0.01252 / 0.01272 | 0.01478 | 1 / 1 / 0 | 1 / 1 | 1.4975% |
| 最终投影，整谱与真实极值损失 | 52,650 | 0.01118 / 0.01241 | 0.01292 | 1 / 0 / 0 | 1 / 1 | 1.5017% |
| 周期局部分支，同损失 | 202,368 | 0.00689 / 0.01260 | 0.00971 | 1 / 0 / 0 | 1 / 1 | 0.8498% |
| 周期局部与最终投影，同损失 | 255,018 | 0.00660 / 0.00974 | **0.00802** | 1 / 1 / 0 | 1 / 1 | 0.9266% |

追加两组沿用[原实验协议](../../../experiments/research/EXP-FWD-039-v51读出层适配.md)。输入为同一份可追溯到十带 MPB 频谱的 v51 数据，训练只用 256 个开发晶胞。验证截面只有 1/79 个采样正例，前 16 与前 64 均已被未适配模型找回。当前样本提供了两侧频率和域间权衡的对照，进一步比较筛选能力需要更多独立正例。原 K5 的 6 个正例在两组新权重下均进入前 16。[成员表](../../../runs/20261201/EXP-FWD-039_202612012358/selection.json) · [原三个对照](../../../runs/20261201/EXP-FWD-039_202612012358/metrics.json)

**保持训练口径。** 五个组都从 K5 全谱 Global–Local 的同一权重起步，沿用其输出均值和方差。后三组使用相同开发行、CPU seed 0 的同一序列、80 次 Adam 更新（batch 64，lr 0.0003，FP32，关闭 TF32）和相同真实极值损失。局部微调使梯度真实穿过后续冻结层；模型始终使用相同推理模式，避免新增随机失活。对照初始权重，实际发生数值变化的张量逐一符合指定范围。新增两组的初始全谱与原试点缓存特征的预测在三个数据集上最大差均为 1.2×10⁻⁷。RTX 5090 本次 80 步训练分别用 13.6 与 10.2 秒，计时包含反向传播与优化，单次运行用于估计试验成本。[配置](../../../configs/research/exp_fwd_039_update_scope.yaml) · [参数组、模型身份与计时](../../../runs/20261201/EXP-FWD-039_202612012358/update_scope/run.meta.json)

**下一项选择。** 保留局部微调作为 v51 适配的基线。先在同一批开发晶胞、同一初始化上比较加入旧域频谱约束前后的结果，单列 K5 原谱误差以及 v51 两侧带边、裕量与排名。若在相同 v51 收益下控制住 K5 回退，再比较更轻量的局部更新。这里各组可训练参数量不同；把收益归因到卷积结构之前，还要补等参数预算对照。[紧凑模型组件置换](EXP-FWD-037-正向代理组件置换.md)

在 WSL Ubuntu 的 `meep_env` 下设置 `CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 PYTHONPATH=src`，运行 `python -m phc2d.workflows.forward.training_studies.v51_update_scope --config configs/research/exp_fwd_039_update_scope.yaml --output <新目录> --device cuda:0` 可从原已冻结的主试点成员训练。使用 `--replay runs/20261201/EXP-FWD-039_202612012358/update_scope` 可从同一父模型装载两个已训练参数组，复核开发成员、几何和标签身份后重新评分。[最终更新张量](../../../runs/20261201/EXP-FWD-039_202612012358/update_scope/updates.pt)
