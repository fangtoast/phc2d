<!--
  Remote continuation contract for the two-stage multi-band diffusion line.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-023：远程多带对扩展

**状态：Planned remote preflight。** 本实验承接 EXP-INV-022 的同一冻结目标和最终条件 checkpoint，但使用新的远程运行谱系。EXP-INV-022 的本地 GPU/CPU 预算和 fixed-batch 证据保持原样，不在本实验中覆盖或改写。

## 执行边界

| 工作 | 执行位置 | 本地行为 |
|---|---|---|
| 数据清单、哈希、配置审计 | Windows/WSL | 允许，小规模读取 |
| prior/conditional Diffusion 训练 | N40 优先，N56 备用 | 不在本地训练 |
| 64 候选采样与轨迹图 | N40/N56 | 不在本地批量采样 |
| MPB 粗筛、密 BZ、局部极值、分辨率复核 | M9 | 不在本地正式 replay |
| 结果汇总和绘图 | 本地 | 只处理已下载的远端制品 |

所有远端作业必须使用不可变部署目录、`DEPLOYED_GIT_COMMIT`、resolved config 和独立 run 目录。远端 GPU 与 M9 作业不得混入 EXP-INV-022 的资源账本。

## 阶段顺序

1. `throughput`：单卡 smoke，验证模型、数据和 CUDA 环境。
2. `prior`：最多 30 个正式 epoch，达到几何 gate 后保存 checkpoint；最多 60 epoch。
3. `conditional`：继承 prior checkpoint，均衡 B1–B2 到 B9–B10；首轮 100 epoch，最多 200 epoch。
4. `sampling`：每个带对 64 个候选，保留轨迹图和 checkpoint hash。
5. M9 replay：每个带对最多 16 个粗筛、2 个密 BZ/分辨率复核，输出真实 MPB 证据。

## 当前准入

- 目标 manifest、数据隔离和 EXP-INV-022 checkpoint 身份必须在远端 preflight 中再次核对。
- 不重复提交已经完成的 M9 候选；候选按 geometry hash 去重。
- 只有远端 MPB 的完整 BZ、局部极值和分辨率门同时通过，才计为目标通过。
- `probe` 可以无计算地检查 Slurm 参数；正式 `submit` 需要显式设置 `PHC2D_REMOTE_SUBMIT=YES`。

## 远端制品

远端 run 至少保留 `run.log`、`run.meta.json`、`config.resolved.yaml`、`metrics.json`、`history.json`、checkpoint hash、候选 manifest、MPB replay 和资源账本。下载后再由本地 acceptance audit 汇总，不把远端日志复制进文档。

机器配置见 [`generative_inverse_remote.yaml`](../../configs/research/generative_inverse_remote.yaml)，GPU worker 见 [`paracloud_inv022_remote_gpu.sh`](../../jobs/paracloud_inv022_remote_gpu.sh)，提交器见 [`paracloud_submit_inv023_gpu.sh`](../../jobs/paracloud_submit_inv023_gpu.sh)。
