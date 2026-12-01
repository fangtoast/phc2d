---
title: 正向预测结果
summary: 查询跨域测试与单域分支消融的主要结论。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-02
reading_time: 2 minutes
primary_layer: L3
---

<!--
  查询跨域测试与单域分支消融的主要结论。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 正向预测结果


| 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|
| 同样 256 个 v51 开发样本、80 步，只更新局部分支或再加读出，目标域裕量 MAE 从 0.01220 降至 0.00971 或 0.00802 | 同时 K5 全谱 MRE 从 0.563% 升至 0.850% 或 0.927%；v51 验证仅一个覆盖正例 | 优先验证原域回放与独立加密带边监督 [受限更新对照](../results/forward/EXP-FWD-039-局部与读出微调.md) · [v51 波矢口径](../results/forward/EXP-FWD-037-v51频谱与带边口径.md) |
| 单域分支消融中，普通完整模型的原域均值优于普通单支 | 容量对照改变排序，组件收益需结合模型规模 | 继续核对容量对照 [证据](../results/forward/EXP-FWD-032-单域分支消融.md) |
| 63 个冻结 seed 0 权重完成 756 个十二域评估组合 | K8、K10、K15 未用于训练或选模 | 按域比较冻结代理 [证据](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |

[正向证据目录](../results/forward/README.md) · [连续查询历史结果](../results/query/README.md) · [物理场与 PINO](../results/field-physics/README.md)
