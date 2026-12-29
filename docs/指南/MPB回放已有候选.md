---
title: MPB 回放已有候选
summary: 从 V2 候选清单复算目标频谱，检查入选的结构、实际求解环境和代理与 MPB 的误差差值。
page_type: how-to
status: draft
audience: 逆向设计实验者与结果复核者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 6 minutes
primary_layer: L4
search:
  boost: 3
---

<!--
  Replay saved inverse candidates with real MPB.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

<a id="mpb-candidate-replay"></a>

# MPB 回放已有候选

已有 V2 10k 的 `candidates.json` 或 `strategy_candidates.json` 时，可以直接用 MPB 复算入选晶胞。这里要回答的问题是，**代理推荐的结构经过求解器计算后，能在多大程度上重现目标频谱**。两份示例都用 TE 极化、31 个高对称路径点和十条带。若手头只有一张全胞掩膜和一个目标频率，下面的 V2 楔形输入和路径协议并不适用。

同一个目标下，清单可能保留了 16 个候选，代理只推荐其中 3 个。复算前要能回答是哪 3 个，复算后要能确认结果仍对应这 3 个。需要先建立清单时，从[准备真实 V2 输入](逆向候选与回放.md#_2)开始。前一篇 CPU 练习的 `synthetic-smoke-0020` 等目标只有 9 个合成位置和 4 条带，缺少 V2 对应的物理波矢与材料来源，不能直接放进下方配置。

## 准备 MPB 复算的输入

在 WSL `Ubuntu` 中进入仓库根目录，激活 `meep_env`。配套数据为 `data/query_dataset_v2_pilot_10000_mpb.npz`，使用生成或排序时对应的同一份数据。先核对候选清单中的目标索引、候选几何和入选索引，再核对数据版本、划分及求解设置。[环境安装](../开始/安装与环境.md)

| 手头的文件 | 使用的配置 |
|---|---|
| `candidates.json`，由 `inverse sample` 生成 | [V2 候选回放配置](../../configs/research/inverse_mpb_replay_v2_10000_pilot.yaml) |
| `strategy_candidates.json`，由 `inverse rerank` 生成 | [V2 多策略回放配置](../../configs/research/inverse_mpb_replay_v2_10000_strategy_pilot.yaml) |

### 看懂清单里的三个编号 { #candidate-ids }

`target_index` 表示本次要复现的目标。`selected_indices` 表示在这个目标自己的候选池里选中了哪些位置。`candidate_local_pos` 在回放输出中表示求解顺序。例如某条记录按 `[7, 1, 4]` 送检，回放的第 0 个结果对应池中索引 7。多策略清单还要检查每个目标的 `strategy_rankings`，避免把不同策略的第一名当成同一个晶胞。

普通回放会优先使用有效的已选索引，名额不足时还可能从排名或原池中补齐。例如只想复算第一名，即使采样时已经设了 `surrogate_top_m: 1`，也要在回放配置里设 `replay_top_m: 1`。因此要保留原始候选清单和实际送检列表。多策略回放对同一目标下重复入选的索引只求解一次。比如两种策略分别选 `[7, 1, 4]` 和 `[7, 5, 1]`，报告六个入选位置时实际只需复算四个候选。这个去重按索引进行，仍需另外核查不同索引的几何是否相同。

### 固定要复算的批次 { #replay-input }

从表中选一份配置，复制到临时目录。下例使用普通候选清单。

```bash
recipe=$(mktemp -d)
cp configs/research/inverse_mpb_replay_v2_10000_pilot.yaml "$recipe/replay.yaml"
```

在副本中设置 `dataset.path` 与 `replay.candidates_path`。前者指向配套数据，后者指向本次回放使用的实际清单。从仓库根目录执行时，可用仓库相对路径。保留 `replay.backend: real_mpb` 和 `replay.require_real_mpb: true`。即使多策略配置中已有来源实验名，也显式写入清单路径，避免[回放入口](../../src/phc2d/replay/runner.py)自动选到同名实验下最近更新的文件。

两份配置均请求 24 个目标，每个目标最多 3 个候选。多策略回放按每个策略选取，并复用重合候选的求解。初次检查普通候选回放时，可将 `replay.n_targets` 和 `replay.replay_top_m` 都设为 `1`。要指定目标，可将清单中的 `target_index` 写入 JSON 整数数组，用 `replay.target_indices_path` 指向该文件。复现实验时按冻结协议设置候选数、选择规则、几何、材料、极化、分辨率和 k 路径。

## 运行 `replay mpb`

```bash
conda activate meep_env
python -c "from meep import mpb"
python -m phc2d.cli replay mpb --config "$recipe/replay.yaml"
```

求解结束后，命令打印运行目录。若环境导入失败，先修复 `meep_env`。若清单找不到或目标不匹配，核对配置路径以及候选与数据的来源。若返回的矩阵与目标尺寸不同，先复核波矢数量和能带数。不要靠截去若干行或列使数组看起来一致。

## 核对回放产物

| 文件 | 核对内容 |
|---|---|
| `results.json` | `replay_backend` 为 `real_mpb`，候选路径和实际目标数符合设置。 |
| `replay_candidates.jsonl` | 逐例核对目标和候选索引，从 `solver_metadata` 检查实际求解设置和阈值化后的几何。 |
| `metrics.json` | 查看回放误差、求解成功率和耗时。 |
| `per_strategy_replay_metrics.csv` | 多策略回放时，比较同一带范围的代理误差、MPB 误差和两者差值。 |

先读 `results.json` 中的 `n_targets_requested`、`n_targets_processed` 和 `target_shape`，再检查 `replay_candidates.jsonl`。记录条数、目标数与独立求解数可能各不相同。普通回放的 `mpb_replay_success_rate` 衡量目标处理的成功情况。即使达到 100%，也不能把它解释为所有候选都复现了目标。

### 区分三个误差 { #replay-errors }

逐目标读取 `per_target_replay_metrics.csv`。同样取 B2–B10 时，代理误差衡量预测谱与目标谱的差，回放误差衡量 MPB 谱与目标谱的差。`surrogate_replay_gap_bands_2_10_pct` 是后者减前者，单位为百分点。例如代理最佳误差 1.2%，回放最佳误差 2.0%，差值就是 +0.8 个百分点。两项最小误差可能来自不同候选，不能据此判断某一个结构被代理低估了多少。

要查同一个结构，先按 `best_candidate_selected_index` 确认回放选中的候选，再核对 `target_bands.npy`、`mpb_replay_bands.npy` 和 `surrogate_pred_bands.npy` 对应行。旧清单可能只存了代理的标量分数，此时预测数组的对应行会用 `NaN` 占位。先看 `band_array_artifacts` 里的可用数与缺失数，缺少预测谱时保留缺失状态，不能把一个总分当作逐波矢预测。

### 回放能证明什么 { #replay-boundary }

V2 路径上的带边可用于这次频谱对照。要判断整个布里渊区的带隙，应另按对应协议加密采样和复核分辨率。[带边采样校准实例](../results/inverse/EXP-INV-022-带边采样校准.md)里，同一晶胞在二维粗网格上覆盖 0.471，加密后却不再覆盖。

先核对候选是否求解成功，再比较预测与复算的频谱。如果要据此声称覆盖目标频率，继续查[波矢采样与带边判据](../概念/MPB与布里渊区.md)。已有批次的结论和求解范围可从[逆向设计结果](../inverse/results.md#inverse-evidence-index)回查。
