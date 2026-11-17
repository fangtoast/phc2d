---
title: INV-GEN-001 C03 MPB 协议审查
summary: 审查现有 31 点 legacy 路径与 81 点 full-BZ 数据，冻结生成式逆向的 MPB 标签候选协议。
page_type: plan
status: draft
audience: 物理求解器维护者、数据工程者与实验执行者
owner: fangtoast
last_reviewed: 2026-11-17
reading_time: 8 minutes
primary_layer: L2
plan_state: active
effective_date: 2026-11-17
superseded_by: null
related_results: []
---

<!--
  INV-GEN-001 C03 MPB protocol audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# INV-GEN-001 C03 MPB 协议审查

## 结论

当前仓库存在两套不能直接合并的频谱协议。

| 协议 | 数据与来源 | k 点 | 物理角色 |
|---|---|---|---|
| Legacy path | `query_dataset_v2_pilot_*.npz`、`paper_like_*.npz` | `Wh=[N,31,10]`；Γ–X–M–Γ 高对称路径；sidecar `paper_like_square_gxm_kpath_v1` 标记为 candidate_unverified | 历史 forward/inverse 兼容和路径任务 |
| Full BZ | `full_cell_binary_bz9_10000_xingyi_v1.h5`、graded 对应数据 | `Wh=[N,81,10]`；9×9 centered unique square BZ；reduced coordinates | 当前 full-cell 全 BZ 数据和后续生成式 Pilot 候选 |

生成式逆向不跨协议拼接标签。81 点全 BZ 是当前首选候选接口，但对新几何族仍需完成 9×9、17×17、25×25 采样和分辨率收敛 Pilot 后才能冻结。

## 现有实现审计

- `src/phc2d/data/full_cell_grid.py` 通过 `build_full_bz_grid(n_side)` 生成奇数边长、中心化、无边界重复的平方网格。`n_side=9` 产生 81 个点。
- `src/phc2d/solvers/mpb.py` 使用 MPB `ModeSolver`，TE 调用 `run_te()`，TM 调用 `run_tm()`，并把频率按每个 k 点升序整理。
- full-cell 配置记录 `num_bands=10`、`band_guard_count=4`、`band_order_policy=frequency_ascending`、`resolution=64`、`mesh_size=3`、`eigensolver_tolerance=1e-7`、`epsilon_air=1.0` 和 `epsilon_material=8.9`。
- `src/phc2d/forward/full_cell_metrics.py::enumerate_adjacent_gaps` 已实现逐相邻带的 `max(lower)`、`min(upper)`、signed width、中心、极值 k 索引和 `complete_gap/pseudo_gap` 判定，应优先复用。

现有 EXP-PHY-001 只覆盖 B/G 冻结结构的 resolution 32/48/64/96/128 收敛，推荐 r64。该证据不能自动覆盖新的孔族和 SDF 分布。EXP-PHY-006 已显示粗 BZ 网格可能把局部 pseudo-gap 标为 complete gap，因此 81 点不能单独作为连续 BZ 数学认证。

## 标签定义

对一组按 k 点排列的频率矩阵 `Wh[k, band]`，给定一基带 `p` 和上带 `p+1`：

```text
f_L = max_k Wh[k, p]
f_U = min_k Wh[k, p + 1]
gap_width = f_U - f_L
gap_center = (f_L + f_U) / 2
gap_ratio = 2 * gap_width / (f_L + f_U)
status = complete_gap if gap_width > 0 else pseudo_gap
```

带索引在 manifest 中使用从 1 开始的物理编号。数组切片使用 `p-1` 和 `p`。完整 BZ 评价保存下带最大值和上带最小值对应的 k 索引。目标频率判定要求 `f_L <= target_frequency <= f_U` 且 `status=complete_gap`。

## TE/TM 语义

现有 MPB 适配器的实际执行字段是 `run_te()` 和 `run_tm()`。在二维 z 不变问题中，项目引用的 Maxwell 约定把 TE 写为 `H_z` 标量本征问题，把 TM 写为 `E_z` 标量本征问题。该数学约定来自 Zotero 条目 `FYGXXUY7` 的正文，但 MPB 运行结果的正式身份仍以 solver metadata 中的 `polarization`、调用分支和版本记录为准。

每个 PhysicsLabel 必须保存：`solver_backend`、Meep/MPB 版本、`run_te` 或 `run_tm` 分支、k 点数组及 hash、k 点坐标系、band 数、guard band 数、band order policy、resolution、mesh size、eigensolver tolerance、材料参数、geometry hash 和 solver status。

## 采样与收敛候选

`mpb_protocol.yaml` 将以下值登记为候选，不宣称已经冻结：

- 训练/初筛：9×9 full BZ，81 点，10 条主带和 4 条 guard band。
- 采样收敛：9×9、17×17、25×25，对比每个目标相邻带的边缘和状态。
- 分辨率收敛：32、64、96、128，参考现有 EXP-PHY-001 的 r64 推荐，但新几何必须重新取样。
- 最终候选：使用密集全 BZ 和带边局部细化。局部细化结果与 81 点标签分字段保存。

31 点 legacy 路径只用于兼容性对照，不能给生成式 full-BZ 候选补标签。k 点重复、路径端点和 full-BZ 边界点必须通过 sidecar/hash 校验后再比较。

## C03 验收条件

- 31 点和 81 点协议的 shape、坐标、来源和角色分开记录。
- 小规模标签保存完整 solver provenance。
- `run_te()`/`run_tm()` 分支和频率归一化语义通过合同测试。
- 新几何完成 k 点采样和 resolution Pilot 后，才冻结正式标签协议。
- 任何完整带隙成功结论都必须有 full-BZ MPB 证据，路径代理结果不能替代。
