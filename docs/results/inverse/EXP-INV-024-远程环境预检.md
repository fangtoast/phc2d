---
title: EXP-INV-024 远程训练环境预检
summary: N56 GPU smoke、运行时兼容性和当前 5090 队列状态记录。
page_type: evidence
status: draft
owner: fangxiao
audience: 逆向设计研究者与远程执行者
last_reviewed: 2026-11-20
primary_layer: L3
experiment_id: EXP-INV-024
evidence_level: training_smoke
evidence_scope: N56 gpu_4090 smoke and gpu_5090 admission
evidence_status: pilot
---

# EXP-INV-024 远程训练环境预检

## 结论

参数化 DiT 的 N56 GPU smoke 已在 `gpu_4090` 分区完成。1 个 epoch、32 个训练样本和 4 个验证样本完成，checkpoint 成功写入，设备为 NVIDIA GeForce RTX 4090，PyTorch 为 2.7.1+cu128。

`gpu_5090` 分区当前可用 GPU 数量为 0。`hp_5090` 对当前账户返回 Invalid account or account/partition combination，因此正式任务使用 `gpu_4090` 回退分区。当前三项正式任务已提交并排队，job 为 `1838533`、`1838534`、`1838535`，调度器给出的预计开始时间为 2026-11-21 14:36:24。

正式配置使用相同 200 epoch、batch size 64 和 300 步扩散预算，四维弱条件平衡覆盖 B2–B3、B3–B4、B4–B5。目标频率和带隙宽度在采样阶段由 PWE 指导加入。

## 证据

N56 部署目录为 `/data/run01/scxl892/inv-gen-001-1474e276`。smoke 使用 40 个参数化结构中的 32/4 train/validation 划分，运行输出保存在 `smoke/run/`。

| 指标 | 结果 |
|---|---:|
| epoch | 1 |
| train_count | 32 |
| validation_count | 4 |
| wall_time_s | 0.5695 |
| parameter_count | 24897 |
| peak_gpu_memory_mb | 18.28 |
| device | NVIDIA GeForce RTX 4090 |

旧 N56 pilot 的 `runtime-pypi` 为 PyTorch 2.5.1+cu124，历史 GPU 为 RTX 4090。该运行时对 RTX 5090 不兼容，当前隔离目录已安装 PyTorch 2.7.1+cu128 及精确 CUDA 依赖。

## 边界

本页只证明训练入口和 checkpoint 写入可运行，不证明三个带对的生成质量、PWE 引导收益或候选结构的 MPB 物理成功。正式任务仍处于队列等待，训练结果和候选 MPB 验收不能提前计入正式完成。
