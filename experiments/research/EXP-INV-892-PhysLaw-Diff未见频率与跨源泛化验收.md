---
title: EXP-INV-892 PhysLaw-Diff 未见频率与跨源泛化验收
summary: 在模型、公式与超参完全冻结后一次性解封 8 个预留频率，并执行 OOD 宽带隙加密复算与跨来源规律迁移验收。
page_type: experiment
status: draft
audience: 光子晶体研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-23
primary_layer: L3
experiment_id: EXP-INV-892
---

# EXP-INV-892 PhysLaw-Diff 未见频率与跨源泛化验收

## 研究问题

1. 在**模型、公式与全部引导超参数冻结后一次性解封**的 8 个 `reserved_requests` 未见频率上，`PhysLaw-Diff`（尤其是 **Gap-Only U-Net + PhysLaw** 与 `G3`）能否在真实 MPB 下超越无引导与纯幅值基线？
2. 逐步抬高目标带宽 `target_width` 进入训练分布外（OOD）区域时，信赖域惩罚能否抑制公式漏洞（Reward Hacking），并通过独立加密复算验证真实宽带隙增益？
3. 同一套冻结规律能否跨 `v51`、`DDPM`、`Flow Matching` 等独立来源保持预测稳定性？

## 正式验收要求

- 核心阳性/阴性代表样本必须在 WSL `Ubuntu` 的 `meep_env` 下独立复算验收。
