---
title: EXP-INV-081 历史几何编辑对恢复
summary: 检查检索与周期变形两端是否具备同协议物理标签。
page_type: experiment
status: draft
owner: fangtoast
audience: 逆向设计研究者
last_reviewed: 2026-12-12
primary_layer: L3
---

# EXP-INV-081 历史几何编辑对恢复

按[冻结配置](../../configs/research/exp_inv_081_edit_recovery.yaml)复用 EXP-INV-027 的 17 个主请求，每个请求按编号配对 64 个原样和周期变形。核对开发母系、两端掩膜、同带对密集频谱及误差，保留全部 1,088 对。两端数值通过才计可用；有几何但未加密或未收敛计可补；无法恢复几何或母系计缺失。身份不符时停止。按母系分组，报告带边变化、裕量变化及超过两端误差之和的方向。历史单次变形不能证明多选项决策有效。无新增求解或训练，封存请求保持关闭。
