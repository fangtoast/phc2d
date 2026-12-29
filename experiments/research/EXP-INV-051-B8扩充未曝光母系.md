---
title: EXP-INV-051 B8 扩充未曝光母系
summary: 验证四个额外未曝光开发母系是否可生成封存窗外的可训练子代。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze an additional B8 lineage expansion pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-051 B8 扩充未曝光母系

**问题：另外四个未曝光开发母系能否产生不进入频率封存窗的可靠 B8 条件？** 先前四个母系的高曝光和引导组合仍未交付，不能证明母系数量是原因；原数据审计明确发现 27 个目标可行母系缺少 B8 窗外抽样。固定从 field、F10、F50、K5 各选上一轮排序中的下一位，且核对 EXP-INV-047 的训练计划对四个母系 B8 抽样均为零。该选择使用了 0.80 开发目标，不是结构盲选检验。[原排序](../../runs/20261209/EXP-INV-043_202612090448/parent_ranking.json) · [高曝光结果](../../docs/results/inverse/EXP-INV-047-B8子代曝光量对照.md)

每母系固定生成向外、向内各一张 32 像素边界变形，沿用两相周期连通分量数保持和种子冻结规则。先核对掩膜身份，对全部验证与测试晶胞进行周期平移、D4 和 1% 像素近重复审计；再在 M9 对 8 张去重掩膜进行冻结协议的密集 TE MPB，并选择代表在 WSL Ubuntu `meep_env` 独立复核。只有数值门通过、确认开隙、误差收紧并按 10% 内缘收缩后仍有不进入 0.775–0.785 和 0.795–0.805 封存窗的正长度频段，才计可训练子代。[配置](../../configs/research/exp_inv_051_b8_more_lineages.yaml)

至少两个额外母系各有一张通过划分及物理门的子代时，才设计保持总训练步数、B8 总抽样量及母系划分的母系多样性对照；仍须使用纯噪声 64 张及三种子原验收门。否则报告逐母系失败与未判定并结束此小试。最多 8 张新增密集频谱，M9 预留 12.67、WSL 复核预留 4、划分审计预留 2，合计上限 20 分配 CPU 小时；零 GPU、零训练。
