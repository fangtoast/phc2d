---
title: EXP-FWD-039 v51 读出层适配
summary: 真带边波矢监督比普通读出微调更准，但验证裕量误差仍高于冻结权重，K5 原域整谱误差显著上升。
page_type: evidence
status: draft
audience: 光子晶体正向代理与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-02
evidence_date: 2026-12-02
experiment_id: EXP-FWD-039
evidence_scope: 单种子冻结 K5 Global–Local 特征后适配最后仿射层，使用固定 v51 随机场子集与 K5 原始验证集
dataset_scope: v51 256 个开发 / 79 个验证随机场母体的 r128 真谱，K5 原始 1000 个 r64 验证晶胞
evidence_level: surrogate_held_out
evidence_status: pilot
validation_backend: surrogate_only
reading_time: 4 minutes
primary_layer: L3
source_artifacts:
  - runs/20261201/EXP-FWD-039_202612012358/metrics.json
  - runs/20261201/EXP-FWD-039_202612012358/selection.json
  - runs/20261201/EXP-FWD-039_202612012358/results.json
---

# EXP-FWD-039 v51 读出层适配

**只用 v51 小样本重训最后一层，真实带边波矢监督优于普通全谱微调，但原域精度回退，目标域裕量误差仍高于冻结模型。** 三个模型分别在 v51 验证集的前 16 名和前 64 名找回唯一一个覆盖 0.57 的 B4–B5 晶胞。下一版应保留原 K5 权重作为参照，并比较域内预测收益与原域遗忘。[逐臂指标及排序](../../../runs/20261201/EXP-FWD-039_202612012358/metrics.json) · [预设判据](../../../experiments/research/EXP-FWD-039-v51读出层适配.md)

## 只改变最后一层时会发生什么

三臂从同一 Global–Local 全谱 checkpoint 出发，归一化器和主干固定。两个训练臂只更新 `head.projection` 的 52,650 个参数，使用相同 80 个批次和最终轮。额外损失把真实 B4 最高频率、B5 最低频率所在波矢的预测分别与对应物理标签比较，频率容差 10⁻⁶ 内的平峰点均分权重。候选排序取预测谱的实际极值。[损失与配置](../../../configs/research/exp_fwd_039_v51_readout.yaml)

| 评估域 | 最后一层 | 两侧带边 MAE，$L$ / $U$ | 裕量 MAE | B2–B10 MRE | 正裕量 TP / FP / FN | 前 16 / 64 命中 |
|---|---|---:|---:|---:|---:|---:|
| v51 随机场验证，1/79 个采样正例 | 原权重 | 0.01155 / 0.01527 | **0.01220** | **1.970%** | 0 / 0 / 1 | 1 / 1 |
| 同上 | 普通全谱微调 | 0.01252 / 0.01272 | 0.01478 | 2.080% | 1 / 1 / 0 | 1 / 1 |
| 同上 | 全谱加真实极值波矢 | **0.01118 / 0.01241** | 0.01292 | 2.082% | 1 / 0 / 0 | 1 / 1 |
| K5 原验证，6/1,000 个采样正例 | 原权重 | **0.00308 / 0.00435** | **0.00408** | **0.563%** | 3 / 4 / 3 | 6 / 6 |
| 同上 | 普通全谱微调 | 0.00542 / 0.01140 | 0.01056 | 1.497% | 1 / 2 / 5 | 4 / 6 |
| 同上 | 全谱加真实极值波矢 | 0.00504 / 0.01076 | 0.01005 | 1.502% | 1 / 1 / 5 | 4 / 6 |

目标域验证上的 B4 峰位 / B5 谷位命中率由原权重的 32.9% / 69.6% 变为普通微调的 27.8% / 81.0%、真极值微调的 36.7% / 83.5%。监督改善了极值位置和两个单独带边的平均误差，但每个晶胞的覆盖裕量取两侧至 0.57 距离的较小者。带边、目标裕量和最终命中须分别度量。训练集有 44/256 个覆盖正例，三个模型的训练裕量 MAE 依次为 0.01259、0.00965、0.00873。验证池只支持一个正例的检索判断。

原定三项门中，前 64 命中持平。真极值微调在新域的裕量 MAE 优于普通微调，仍高于原权重；原域 MRE 相对回退约 167%，超过 5% 上限。这个结果限定于已测试的更新范围、标签构成与训练预算。相同数据和损失下扩大到周期局部分支的对照见[局部与读出微调](EXP-FWD-039-局部与读出微调.md)。

## 训练标签与复算

v51 的随机场晶胞经 MPB 带隙认证，几何筛选偏向有至少一个可认证开隙的结构。开发与验证沿用原始划分，按数值随机场种子处理两种母体前缀并去重，排除 K5 派生结构。开发取 256 个随机场母体，原验证中能在本机逐行核实完整 r128 求解器协议、几何与两份源频谱的 79 个母体全部进入验证。两侧均取有序 9×9 完整布里渊区波矢上的十带。v51 标签用 r128，K5 标签用 r64；两域反映各自协议上的误差。此试验使用既有真实频率标签，训练和评价未新增 MPB 求解。[冻结成员和逐行 SHA](../../../runs/20261201/EXP-FWD-039_202612012358/selection.json) · [WSL 源谱核对](../../../runs/20261201/EXP-FWD-039_202612012358/cohort_validation.log)

以下两条命令从仓库根目录运行。第一步使用本地 v51 谱索引、原 MPB 和 HDF5 归档冻结数据，第二步在 WSL Ubuntu 的 `meep_env` 恢复原权重并训练。输出目录应与原始证据分开。生成的 `readouts.pt` 含两套最后一层参数、模块路径及原 checkpoint SHA，便于在同一骨干上回放。[原始运行元数据](../../../runs/20261201/EXP-FWD-039_202612012358/run.meta.json)

```bash
cfg=configs/research/exp_fwd_039_v51_readout.yaml
out=.agent/exp-fwd-039-replay
export PYTHONPATH=src CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -m phc2d.workflows.forward.training_studies.v51_spectrum_cohort --config "$cfg" --output "$out"
python -m phc2d.workflows.forward.training_studies.v51_readout --config "$cfg" --output "$out"
```
