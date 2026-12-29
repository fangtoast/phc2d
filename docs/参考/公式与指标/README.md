---
title: 从频率数组到带隙与设计指标
summary: 按单位、数组轴、能带极值、设计目标、预测误差和物理回放顺序核对计算。
page_type: reference
status: draft
audience: 科研接手者、研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 6 minutes
primary_layer: L2
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 从频率数组到带隙与设计指标

拿到一个 `Wh` 数组，先确认各轴和单位，再选出要比较的频带和波矢。下面以“第四和第五条带之间能否容纳 0.57”为例，说明哪些数值可以直接计算，哪些判断还需要额外数据。

## 频率、坐标和数组约定

| 符号或字段 | 约定 | 常见误读 |
|---|---|---|
| $a$、$\lambda$ | 晶格常数与真空波长，使用同一长度单位 | 把真空波长换成介质内波长 |
| $f$、$\omega$、$\tilde f$ | 普通频率、角频率、归一化频率，$\tilde f=fa/c=\omega a/(2\pi c)=a/\lambda$ | 将 0.57 当成以 Hz 计的频率 |
| $\mathbf k$ | 波矢，须记录基矢、坐标和顺序 | 用路径上第几个点代替物理坐标 |
| `Wh[N,Q,B]` | 样本、波矢、能带。单个晶胞为 `[Q,B]` | 把批次轴写入单样本目标 |
| $n$、$n+1$ | 论文带序从 1 开始，Python 列号为 `n-1`、`n` | 将 B4 读成第 5 列 |

解析几何参数 $\rho$ 经材料映射得到 $\varepsilon(\mathbf r)$。在给定 $\mathbf k$ 的 Bloch 边界下求解 Maxwell 本征问题，得到离散本征值 $(\omega/c)^2$。如果模型输出经过标准化，先用训练时的统计量还原为约定的频率，再找带边。若样本包含局部加密点，按该样本自己的坐标列表核对频率行。

## 从单个晶胞读出带隙

### 带边与目标裕量

在同一组已计算的波矢 $S$ 上，定义

$$
L=\max_{\mathbf k\in S}\tilde f_n(\mathbf k),\qquad
U=\min_{\mathbf k\in S}\tilde f_{n+1}(\mathbf k).
$$

| 问题 | 计算方式 | 判断 |
|---|---|---|
| 有没有开隙 | $w=U-L$ | 正值表示在集合 $S$ 上开隙 |
| 带隙相对多宽 | $2w/(L+U)$ | 有正带隙且中心频率为正时比较 |
| 目标 $t$ 是否在内 | $m=\min(t-L,U-t)$ | 正值覆盖，零在边缘，负值在外 |
| 两个极值在哪里 | 分别取下带最大值和上带最小值的索引 | 两个索引可以不同 |

对[开发校准晶胞](../../results/inverse/EXP-INV-022-带边采样校准.md)，$L\approx0.560371$，$U\approx0.581632$。带宽约为 0.021261，目标 0.57 的裕量约为 0.009629。将目标改为 0.60，裕量约为 −0.018368。几何和带宽都没有变化。

### 直接调用已有算子

```python
from phc2d.physics.bandgaps import enumerate_adjacent_gaps

def inspect_target(bands, lower_band, target):
    gap, = enumerate_adjacent_gaps(
        bands,
        lower_band_min_one_based=lower_band,
        lower_band_max_one_based=lower_band,
    )
    margin = min(target - gap.lower_edge_frequency,
                 gap.upper_edge_frequency - target)
    return gap.signed_width, margin, gap.lower_edge_k_index, gap.upper_edge_k_index
```

给函数传入一张晶胞的二维频率数组。返回的最后两个整数用于查原始 `k_points`。这个计算只遍历提供的行。数值验收还要遵守相应的加密和分辨率协议，具体实现见[相邻带隙算子](../../../src/phc2d/physics/bandgaps.py)。

## 预测误差与候选比较

### 预测能带

令 $i$ 表示晶胞，$j$ 表示展开后的频率位置。逐点平均相对误差为

$$
\mathrm{MRE}=\frac{1}{N D}\sum_{i=1}^{N}\sum_{j=1}^{D}
\frac{|\hat y_{ij}-y_{ij}|}{\max(|y_{ij}|,\epsilon)}.
$$

分母下限 $\epsilon$ 由协议决定。展示百分数时乘以 100。各点相对误差取平均和两个范数求比通常不同，特别是含零频点时。比较两个模型前还要对齐能带集合、数据划分和归一化方法。[频谱多指标合同](../频谱多指标合同.md)列出不同汇总口径。

### 逆向生成

整谱任务可从 $K$ 个候选中取最小目标距离。代理选出的最优候选和求解器复算后的最佳候选可能不同。检查 `best_of_k_surrogate_mre`、`best_of_k_replay_mre`、`surrogate_replay_gap` 时，先核对入选规则、复算集合以及差值方向。

指定频率任务则要同时报告生成数、确认命中数、确认未命中数和未判定数。若生成 $K$ 个，确认命中 $h$ 个，未判定 $u$ 个，整批命中比例的可行范围是 $[h/K,(h+u)/K]$。它描述未知结果的影响，和由抽样波动产生的置信区间含义不同。

## 场与计算成本

本征场比较前要对齐场分量、归一化和复相位。场误差衡量预测的空间结构，频率误差衡量本征值，物理残差衡量预测对离散方程的满足程度。三者分别报告。

运行时间反映实际等待多久。CPU 小时和 GPU 卡时反映占用了多少计算资源。比较选样策略时，把候选生成、代理评分、MPB 复核和失败重试分开统计，才能找到值得优化的步骤。

更细的定义按原地址保留在[符号与单位](符号与单位.md)、[结构与 MPB](结构与MPB.md)、[本征场与 PINO](本征场与PINO.md)和[正向与逆向指标](正向与逆向指标.md)。早期推导见[物理与数据公式手册](../../reports/phc2d_physics_data_formula_guide_20260803.md)。
