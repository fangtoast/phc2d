---
title: 逆向设计结果
summary: 候选生成、代理排序、Objective-Bridge、真实 MPB 回放和全胞 Stage-A 预检索引。
page_type: landing
status: draft
audience: 逆向设计研究者、复现执行者与证据审阅者
owner: 研究生维护
last_reviewed: 2026-11-04
reading_time: 5 minutes
primary_layer: L3
---

<!--
  Inverse design result landing page.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向设计结果

当前方法规划见[纯代理逆向路线](../../planning/鲁棒带隙逆向/研究总方案.md)。[EXP-INV-012 来源8结果](EXP-INV-012-来源8梯度与物理复核.md)、[EXP-INV-013 三来源对照](EXP-INV-013-三来源纯代理对照.md)、[EXP-INV-014 反馈对照](EXP-INV-014-物理反馈对照.md)及[EXP-INV-015 制造鲁棒对照](EXP-INV-015-制造鲁棒对照.md)已完成 M9 复核和预选 WSL 独立对照；[EXP-INV-016 独立来源纯代理结果](EXP-INV-016-独立来源纯代理结果.md)与[物理反馈配对结果](EXP-INV-016-独立来源与物理反馈结果.md)已完成锁定终点物理比较及预选角色高精度对照。下列历史证据不因重规划升级为梯度或反馈有效性结论。

探索性诊断：[鲁棒带隙逆向可用性审计](鲁棒带隙逆向可用性审计.md)。该 validation 审计的数值门尚未满足，不属于正式逆向结果。

## 已形成训练或回放证据

| 结果页面 | 状态与边界 |
|---|---|
| [EXP-INV-025 连续频率生成粗筛](EXP-INV-025-连续频率生成粗筛.md) | v51三种子768个未筛选生成结果已完成81点MPB粗筛及粗命中密集复核 |
| [EXP-INV-026 扩充开发数据对照](EXP-INV-026-扩充开发数据对照.md) | 新增626个开发晶胞的三种子匹配比较，已完成粗命中密集复核 |
| [EXP-INV-018 DiT 与孔布局](EXP-INV-018-DiT与孔布局.md) | 固定预算的像素生成、参数生成与几何检索对照，含 M9 回放和 WSL 精细复算 |
| [EXP-INV-018 Bloch 投影与残差排序](EXP-INV-018-Bloch投影与残差排序.md) | 连续 Bloch 引导的投影检验、二值界面修正与物理残差排序 pilot |
| [EXP-INV-019 扩散生成与物理复核](EXP-INV-019-扩散生成物理闭环.md) | 单种子 DDPM 与随机各20例 MPB 粗筛均未覆盖0.57，有限加密结果与候选质量单列 |
| [EXP-INV-024 远程训练环境预检](EXP-INV-024-远程环境预检.md) | N56 GPU smoke 已通过，5090 分区等待资源 |
| [EXP-INV-024 训练、采样与 MPB 结果](EXP-INV-024-训练采样与MPB结果.md) | 三模型条件训练、plain/PWE 采样和 120 个候选的 M9 MPB 结果，当前目标命中为 0 |
| [EXP-PHY-008 M9 资源与 MPB 预检](EXP-PHY-008-M9资源预检.md) | 40 个参数化结构、4 worker、16 GB 节点内存，MPB 标签全部完成 |
| [多代理 surrogate rerank](inverse_surrogate_rerank_v2_10000_20260630.md) | 历史代理排序证据 |
| [10k inverse 重训](inverse_retrain_v2_10000_20260706.md) | 历史 inverse retrain 证据 |
| [Test625 real-MPB replay](inverse_mpb_replay_mixture_v2_10000_test625_20260706.md) | 625-target 真实求解器回放；保留协议边界 |
| [A2 单 seed 正式协议](a2_inverse_single_seed_formal_20260727.md) | 单 seed 结果，不能外推为跨 seed 结论 |
| [Objective-Bridge seed0](a2_inverse_objective_bridge_seed0_v1_20260727.md) | 目标桥接的 seed0 证据 |
| [多代理修复后验证](a2_inverse_surrogate_postrepair_validation_v2_20260802.md) | 候选健康度与 pilot 验证 |

## 全胞 Stage-A 准备证据

| 结果页面 | 证明了什么 |
|---|---|
| [Full-cell codec 预检](full_cell_inverse_codec_preflight_20260806.md) | codec 和 decoder 合同；不是训练或 replay 证据 |
| [Stage-A CPU 预检](full_cell_inverse_stage_a_cpu_preflight_20260806.md) | 真实 10k 数据上的 15-case 合同预检 |
| [Stage-A runner smoke](full_cell_inverse_stage_a_runner_smoke_20260806.md) | 可断点续训 runner 的小数据 smoke |
| [Stage-A 波次 dry-run](full_cell_inverse_stage_a_wave_dryrun_20260806.md) | manifest、状态和并发编排；不证明实际 GPU 容量 |

逆向报告必须区分 surrogate MRE、候选排序和 real-MPB replay MRE；smoke、dry-run 与 preflight 不能写成正式训练结果。

[返回研究结果与报告](../README.md)

- [EXP-INV-020 条件扩散与 MPB 验证](EXP-INV-020-条件扩散与物理复核.md)：邻域隔离数据、目标条件采样与物理 replay。
- [EXP-INV-022 带边采样校准](EXP-INV-022-带边采样校准.md)：B3–B4 与 B4–B5 的开发结构密 BZ 和分辨率证据。
- [EXP-INV-022 多带对首轮验证](EXP-INV-022-多带对首轮验证.md)：九带对的第一轮生成和 MPB 复核结果。
- [EXP-INV-022 单模型九带对验证](EXP-INV-022-单模型九带对验证.md)：同检查点多批次生成及九组本机 MPB 证据。

- [EXP-INV-027 DiT 与 cVAE 诊断](EXP-INV-027-DiT与cVAE诊断.md)：三种子物理复核、图块接缝与阈值连接。
- [EXP-INV-027 B4 单请求三模型对照](EXP-INV-027-B4单请求三模型对照.md)：固定 64 候选的交付记录、晶胞图册和成本。
- [EXP-INV-031 B4 带隙重建诊断](EXP-INV-031-B4带隙重建诊断.md)：认证母系加噪对照、U-Net 重建及第二轮门槛。
- [EXP-INV-032 B4 纯噪声采样与母系增量](EXP-INV-032-B4纯噪声采样与母系增量.md)记录逐种子交付、B3/B7 对照、可交付晶胞及 M9 求解账目。
- [EXP-INV-033 B4 母系数量与抽样份额](EXP-INV-033-B4母系数量与抽样份额.md)记录固定训练份额的母系数量对照、固定母系数的份额对照和 B3/B7 回退。
