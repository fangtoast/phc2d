---
title: EXP-FWD-035 等量补样对照
summary: 从已有 K5 训练标签中定向选取 32 个目标正例和 32 个边界负例，与等量随机补样做三种子对照。
page_type: research_experiment
status: draft
audience: 正向模型和主动学习研究者
owner: fangtoast
last_reviewed: 2026-12-01
reading_time: 4 minutes
primary_layer: L3
---

<!--
  Paired retrospective target-positive and near-boundary supplementation.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-FWD-035 等量补样对照

给模型增加相同数量的已标注晶胞时，加入真正覆盖目标的晶胞和刚好错过目标的晶胞，能否改善 B4–B5 在 0.57 的检索和正例上带边？问题来自 [EXP-FWD-034](../../docs/results/forward/EXP-FWD-034-指定带边损失试点.md) 中 6 个验证正例全部被绝对裕量门漏报。

## 样本分配

继承 [034 配置](../../configs/research/full_cell_target_pair_exp_fwd_034_v1.yaml) 的 K5 Binary 10k、TE 标签、原始 9 × 9 全 BZ 采样、256 个基础训练晶胞和完整的 1,000 个验证晶胞。原始 8,000 个训练晶胞中的其余 7,744 个构成唯一补样池。对任一晶胞，$m=\min(0.57-\max_k\omega_4,\min_k\omega_5-0.57)$。训练池支持 45 个 $m>0$ 的正例及 67 个 $-0.005\le m\le 0$ 的边界负例。以下三份名单一经产生，所有训练随机种子共享。

| 训练组 | 固定新增样本 | 总量 | 每个种子的优化步数 |
|---|---|---:|---:|
| 基础组 | 复原 034 的 train 子集并核对样本索引 SHA | 256 | 80 |
| 随机补样 | 从 7,744 个候选按稳定 sample-ID 加冻结 salt 的哈希随机选 64 个，选样时不使用裕量 | 320 | 100 |
| 定向补样 | 用已有真实带边标记两层，按各自冻结 salt 选 32 个正例和 32 个边界负例 | 320 | 100 |

全部组使用相同的紧凑 Global–Local、带边 Smooth L1 权重 0.1、整谱损失、AdamW、micro/effective batch 32/64、FP32 和 20 epoch，仅按验证 B2–B10 MRE 最低值取权重。每组的标准化器只由该组训练标签拟合。三组分别取训练种子 0、1、2，基础组 seed 0 沿用 034 已核验权重，其余从零训练。随机与定向两组的样本量、更新数、标签来源均相同。与基础组的差异同时包含增加样本和增加 20 次更新。

## 分割与评价

核对原 HDF5 的 SHA、原始行、样本 ID、几何/参数/64 网格内容哈希和有序傅里叶系数指纹。训练与验证、训练与封存测试的身份比对只读键和分割元数据。探查结构是否共享**相同系数**时排除填充比例和二值化阈值。生成器的 `paired_coefficient_seed` 为空，指纹支持在已记录参数下的同源核对，更远的派生和近重复关系保持未知。整个选样与训练流程不访问测试标签。

三份名单在训练前冻结。唯一主比较是 **定向补样相对随机补样**。在每个种子的原验证集按连续预测裕量降序取前 64 名，同分时原始行号靠前者优先。继续验证此方向需同时满足以下条件：

1. 三个种子的平均前 64 名命中数严格高于随机补样。
2. 在 6 个验证正例上，至少两个配对种子的上带边 MAE 低于随机补样。
3. B2–B10 整谱 MRE 的三种子均值相对随机补样回退不超过 5%。

另外报告两侧带边 MAE、裕量 MAE、正例上带边有符号偏差、正裕量判定的真阳性和误报，以及训练和推理用时。K5 验证集参与了 checkpoint 选择，独立来源的结果需要单列。训练资料是全池已有的 MPB 标签，定向选样需先知道每个候选是否接近目标，因此本对照不能给出面向未标注池的 MPB 节省量。

[冻结的采样与决策参数](../../configs/research/full_cell_target_pair_sampling_exp_fwd_035_v1.yaml) · [原始带边损失试点](EXP-FWD-034-指定带边损失试点.md)

## 本地复现入口

在仓库根目录的 WSL Ubuntu `meep_env` 内使用下面的命令。原始数据为 `data/full_cell_binary_fourier_k5_bz9_10000_xingyi_v1.h5`，SHA-256 为 `7d2c6bef128c7ee61e0c5ca0eb9561b95992ccf8e53f325274c4889752ea86b6`。基础子集由 034 的 salt `exp-fwd-034-k5-binary-pilot-v1` 复原，再核对冻结行号 SHA。

`run_study.py` 复用 `phc2d.data.sampling.select_nested_sample_indices`。为每个候选计算 UTF-8 字符串 `salt|sample_id` 的 SHA-256，按摘要、原始行号升序取所需行数。随机、正例和边界负例三个 salt 分别为 `exp-fwd-035-random-v1`、`exp-fwd-035-positive-v1` 和 `exp-fwd-035-near-negative-v1`。适配器把三份原始行号写成 HDF5 视图，晶胞与频谱仍来自同一上游文件，再调用 `python -m phc2d.forward.full_cell`。验证使用 `phc2d.forward.evaluation.pool_ranking.evaluate_margin_ranking` 复核前 64 名。指定新的输出目录可以保留既有结果。

~~~bash
export CUDA_DEVICE_ORDER=PCI_BUS_ID OMP_NUM_THREADS=2 PYTHONPATH=src
run035=runs/20261201/EXP-FWD-035_202612012223
python "$run035/run_study.py" --out "$run035" --phase all
python "$run035/replay_validation.py" --out "$run035"
~~~

[配对实验结果](../../docs/results/forward/EXP-FWD-035-等量补样对照.md) · [三种子完整汇总](../../runs/20261201/EXP-FWD-035_202612012223/comparison.json) · [冻结的训练成员表](../../runs/20261201/EXP-FWD-035_202612012223/selection_manifest.json)
