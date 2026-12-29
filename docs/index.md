---
title: 二维光子晶体的自动化设计
summary: 给定目标能带或工作频率，计算机如何寻找可行的晶胞，又怎样把它变成器件？
page_type: landing
status: draft
audience: 科研接手者、研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 5 minutes
primary_layer: L0
hide:
  - path
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 二维光子晶体的自动化设计 { #phc2d }

**给出一组目标能带，计算机能找到怎样的晶胞？** phc2d 研究如何从光学要求反推二维光子晶体的材料排布，用数值求解器验证候选，再从结果中学习下一轮该怎样改。我们希望最终能自动设计具有指定透射或导光性能的器件。

<div class="phc-routes" markdown="1">

[项目全景](概念/项目全景.md)　[安装与环境](开始/安装与环境.md)　[第一个 MPB 算例](开始/用MPB计算第一张能带图.md)　[Python API](参考/API.md)　[命令行](参考/CLI与配置.md)

</div>

## 目标频率落在带隙里吗 { #check-target }

先用两个已经算过的晶胞试一试。令 $L$ 为第四条能带的最高频率，$U$ 为第五条能带的最低频率。目标频率 $t=a/\lambda$ 落在两条带之间的条件是 $L<t<U$。

<div class="phc-lab" markdown="1">

<div class="phc-code" markdown="1">

**Python 3** · 只用标准库

```python
gaps = {
    "A": (0.543258, 0.615063),
    "B": (0.560371, 0.581632),
}

for t in (0.57, 0.60, 0.62):
    hits = []
    for name, (lo, hi) in gaps.items():
        if lo < t < hi:
            hits.append(name)
    print(f"{t:.2f}", hits)
```

```text
0.57 ['A', 'B']
0.60 ['A']
0.62 []
```

</div>

<div class="phc-demo" role="group" aria-label="交互示例，两个晶胞的带隙" markdown="1">

<div class="phc-demo-title">移动频率线，观察两个带隙</div>
<p class="phc-sub">TE 偏振 · B4–B5 · MPB 计算值</p>

<div class="phc-sample" data-low="0.543258" data-high="0.615063" markdown="1">

![参考晶胞 A 的介电材料分布](assets/figures/cell-a.svg)

<div class="phc-interval"><b>晶胞 A</b><span>0.5433 – 0.6151</span><div class="phc-track"><i></i></div></div>
<p><strong>覆盖</strong></p>
</div>

<div class="phc-sample" data-low="0.560371" data-high="0.581632" markdown="1">

![校准晶胞 B 的介电材料分布](assets/figures/cell-b.svg)

<div class="phc-interval"><b>晶胞 B</b><span>0.5604 – 0.5816</span><div class="phc-track"><i></i></div></div>
<p><strong>覆盖</strong></p>
</div>

<div class="phc-control" hidden>
<label for="frequency">目标频率 a / λ <output for="frequency">0.570</output></label>
<input id="frequency" type="range" min="530" max="630" step="1" value="570">
<div class="phc-scale"><span>0.530</span><span>0.630</span></div>
<div class="phc-choices"><span>试一试</span><button type="button" data-set="570">0.570</button><button type="button" data-set="600">0.600</button><button type="button" data-set="620">0.620</button></div>
</div>

<p class="phc-answer" aria-live="polite">在 0.570，两个晶胞均覆盖目标。改成 0.600 后，只有 A 仍然覆盖。</p>

</div>

</div>

0.57 有两种不同的解。把要求提高到 0.60，晶胞 B 的上边缘就太低了。再提高到 0.62，这两个候选都不满足要求，计算机应该去哪里找下一张晶胞？[设计案例](planning/生成式逆向/按目标频率设计光子晶体.md)给出了这两张晶胞的来源和检验过程。

<a id="推荐阅读顺序"></a>
<a id="_1"></a>

## 技术教程 { #tutorials }

如果你手里还没有研究数据，前四讲都可以独立运行，各有一份可下载的 Python 脚本和用于核对的输出。手里已有候选清单或实验编号时，可以从后两讲开始。

| 任务 | 准备条件 | 跑完以后怎样判断 |
|---|---|---|
| 1　[计算第一张能带图](开始/用MPB计算第一张能带图.md) | MPB、NumPy、Matplotlib | 改变柱子半径，解释 0.38 为什么离开带隙 |
| 2　[从数组验算带隙](开始/从能带判断设计是否合格.md) | phc2d 基础包 | 找出让 0.471 从命中变为未命中的那一行 |
| 3　[训练并读取预测](开始/第一次正向预测.md) | 训练依赖、CPU | 确认权重已加载，把最大的偏差追到原始晶胞 |
| 4　[筛选逆向候选](指南/逆向候选与回放.md) | 训练依赖、CPU | 将四选二改为四选一，检查候选池和排序是否改变 |
| 5　[复算入选结构](指南/MPB回放已有候选.md) | V2 候选、数据和 MPB | 比较代理分数和求解器结果，找出排序失误 |
| 6　[复现已有实验](指南/分级复现.md) | 实验编号及对应材料 | 分清复现了程序、模型结果还是物理结论 |

## 为什么需要数据与正向预测 { #reading-chapters }

如果每次改动都调用 MPB，成本会迅速累积。一次[九带对设计测试](results/inverse/EXP-INV-034-九带对交付测试.md)评估了 5,184 个候选，复用部分历史结果后仍新增了 4,032 组求解，累计约 2,885 个 CPU 小时。保存每次求解得到的结构和能带，就能训练正向模型，先估计哪些候选值得精算。

<a id="inverse"></a>
<a id="data"></a>
<a id="forward"></a>
<a id="physics"></a>

| 模块 | 输入与输出 | 要回答的技术问题 |
|---|---|---|
| [逆向设计](inverse/README.md) | 目标频谱或带对与频率 → 一批候选晶胞 | 怎样生成新形状、修改已有结构？ |
| [数据建设](data/README.md) | 晶胞、材料与波矢 → 频率数组和来源记录 | 下次求解该优先补哪个频段？ |
| [正向预测](forward/README.md) | 材料分布 → 估计的能带 | 整体误差小，带边也一定准吗？ |
| [物理与器件](physics/README.md) | 周期晶胞 → 数值带边，有限结构 → 透射与损耗 | 从带隙到波导还需要验证什么？ |

<a id="_2"></a>

## 目前能做到哪一步 { #progress }

在部分指定的带对和频率上，我们已经找到了通过 MPB 复核的晶胞，也完成过有限阵列的 Meep 仿真。任意目标下的稳定调频和器件自动化设计仍是开放问题。[研究索引](结果/README.md)汇总了各方向的结论、条件和下一步。

## 查公式、参数和实验 { #_3 }

- 第一次接触能带图，先读[晶胞、能带和 Bloch 定理](概念/物理基础.md)。要核对单位、维度和计算公式，查[参考手册](参考/README.md)。
- 已有模型或数据文件，从[手头的材料](开始/README.md)出发。查某次实验的输入和复核范围时，按[实验编号](results/README.md)定位。
