---
title: MPB 回放已有候选
summary: 从 phc2d 的候选 JSON 和配套 V2 数据起步，用真实 MPB 复算并核对频谱。
page_type: how-to
status: draft
audience: 逆向设计实验者与结果复核者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 4 minutes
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

用 MPB 复算已经生成的晶胞，对照候选的代理预测和对应目标频谱。以下步骤适用于 V2 10k 的 `candidates.json` 和 `strategy_candidates.json`，直接从已有清单起步。需要准备清单时，先看[生成与排序候选](逆向候选与回放.md)。

## 准备 MPB 复算的输入

在 WSL `Ubuntu` 中进入仓库根目录，激活 `meep_env`。配套数据为 `data/query_dataset_v2_pilot_10000_mpb.npz`，使用生成或排序时对应的同一份数据。先核对候选清单中的目标索引、候选几何和入选索引，再核对数据版本、划分及求解设置。[环境安装](../开始/安装与环境.md)

| 手头的文件 | 使用的配置 |
|---|---|
| `candidates.json`，由 `inverse sample` 生成 | [V2 候选回放配置](../../configs/research/inverse_mpb_replay_v2_10000_pilot.yaml) |
| `strategy_candidates.json`，由 `inverse rerank` 生成 | [V2 多策略回放配置](../../configs/research/inverse_mpb_replay_v2_10000_strategy_pilot.yaml) |

从上表选一份配置，复制到临时目录。下例使用普通候选清单。

```bash
recipe=$(mktemp -d)
cp configs/research/inverse_mpb_replay_v2_10000_pilot.yaml "$recipe/replay.yaml"
```

在副本中设置 `dataset.path` 与 `replay.candidates_path`。前者指向配套数据，后者指向本次回放使用的实际清单。从仓库根目录执行时，可用仓库相对路径。保留 `replay.backend: real_mpb` 和 `replay.require_real_mpb: true`。

两份配置均请求 24 个目标，每个目标最多 3 个候选。多策略回放按每个策略选取，并复用重合候选的求解。初次检查普通候选回放时，可将 `replay.n_targets` 和 `replay.replay_top_m` 都设为 `1`。要指定目标，可将清单中的 `target_index` 写入 JSON 整数数组，用 `replay.target_indices_path` 指向该文件。复现实验时按冻结协议设置候选数、选择规则、几何、材料、极化、分辨率和 k 路径。

## 运行 `replay mpb`

```bash
conda activate meep_env
python -c "from meep import mpb"
python -m phc2d.cli replay mpb --config "$recipe/replay.yaml"
```

求解结束后，命令打印运行目录。若环境导入失败，先修复 `meep_env`。若清单找不到或目标不匹配，核对配置路径以及候选与数据的来源。

## 核对回放产物

| 文件 | 核对内容 |
|---|---|
| `results.json` | `replay_backend` 为 `real_mpb`，候选路径和实际目标数符合设置。 |
| `replay_candidates.jsonl` | 逐例核对目标和候选索引，从 `solver_metadata` 检查实际求解设置和阈值化后的几何。 |
| `metrics.json` | 查看回放误差、求解成功率和耗时。 |
| `per_strategy_replay_metrics.csv` | 多策略回放时，比较同一带范围的代理误差、MPB 误差和两者差值。 |

这两份 V2 配置计算 TE 极化下 31 点 k 路径上的十条能带。路径上的带边用于这次频谱对照；全布里渊区带隙应按对应协议加密采样和复核分辨率。[带边采样校准实例](../results/inverse/EXP-INV-022-带边采样校准.md)

先核对候选是否求解成功，再比较预测与复算的频谱。如果要据此声称覆盖目标频率，继续查[波矢采样与带边判据](../概念/MPB与布里渊区.md)。已有批次的结论和求解范围可从[逆向设计结果](../inverse/results.md#inverse-evidence-index)回查。
