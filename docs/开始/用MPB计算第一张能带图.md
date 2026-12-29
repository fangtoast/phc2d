---
title: 用 MPB 计算第一张能带图
summary: 改变正方晶格中介质柱的半径，计算两张 TM 能带图，判断 0.38 是否落在采样路径的第一处带隙内。
page_type: tutorial
tutorial_script: first_bands.py
status: draft
audience: 第一次计算光子晶体能带的研究者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 6 minutes
primary_layer: L4
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 用 MPB 计算第一张能带图

把一根介质圆柱放在正方形晶胞中央，沿两个方向周期重复。现在只把柱子加粗，原来落在第一条和第二条能带之间的频率 0.38，还在这个间隔里吗？

下图对照脚本算出的两组带边。浅绿色标出沿采样路径找出的间隔，橙色虚线是目标频率。**半径从 $0.20a$ 增大到 $0.26a$ 后，第二条带的最低点降到了虚线下方。** 我们将从空目录复算两张能带图，找出决定结果的两个波矢。

![左图半径为晶格常数的 0.20 倍，目标虚线位于绿色间隔内。右图半径增到 0.26 倍，虚线已在间隔上方。](../assets/figures/mpb-first-bands.svg)

## 1. 准备求解环境

在 Windows 终端执行 `wsl -d Ubuntu`，进入已安装 conda 的 Ubuntu。示例直接使用 MPB 的 Python 接口、NumPy 和 Matplotlib，不依赖项目数据、权重或图形桌面。

如果 `conda env list` 中还没有 `meep_env`，先按 [Meep 安装说明](https://meep.readthedocs.io/en/latest/Installation/)创建环境。已有该环境时跳过这条命令。

```bash
conda create -n meep_env -c conda-forge pymeep numpy matplotlib
```

激活环境并确认当前解释器能导入求解器，再进入自己的练习目录。

```bash
conda activate meep_env
python -c "import meep as mp; from meep import mpb; import numpy, matplotlib; print(mp.__version__)"
mkdir -p ~/mpb-first-bands
cd ~/mpb-first-bands
```

## 2. 计算两种半径的能带

把晶格常数 $a$ 设为长度单位。圆柱沿 $z$ 方向无限延伸，相对介电常数为 12，背景为空气。本例看 TM 偏振，电场沿柱轴。只需给 MPB 一根圆柱和晶胞尺寸，周期性由求解器施加。

在网页顶部下载 `first_bands.py`，将它放到刚才的练习目录。也可以直接复制下面的完整代码。在当前目录运行 `nano first_bands.py`，粘贴后按 `Ctrl+O`、回车、`Ctrl+X` 保存退出。

```python
import meep as mp
from meep import mpb
import numpy as np
from matplotlib.figure import Figure

mp.verbosity(0)
mpb.verbosity(0)
gamma = mp.Vector3(0, 0)
x = mp.Vector3(0.5, 0)
m = mp.Vector3(0.5, 0.5)
points = mp.interpolate(9, [gamma, x, m, gamma])
xy = np.array([(k.x, k.y) for k in points])
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def bands(radius):
    rod = mp.Cylinder(radius=radius, material=mp.Medium(epsilon=12))
    solver = mpb.ModeSolver(
        geometry_lattice=mp.Lattice(size=mp.Vector3(1, 1)),
        geometry=[rod], k_points=points, resolution=32, num_bands=4,
    )
    solver.run_tm()
    return np.asarray(solver.all_freqs).copy()


target = 0.38
fig = Figure(figsize=(8.6, 4.2), layout="constrained")
axes = fig.subplots(1, 2, sharey=True)
for ax, radius in zip(axes, (0.20, 0.26)):
    W = bands(radius)
    L, U = W[:, 0].max(), W[:, 1].min()
    print(f"r/a={radius:.2f}  shape={W.shape}  L={L:.5f}  U={U:.5f}  "
          f"width={U-L:.5f}  hit={L < target < U}")

    if U > L:
        ax.axhspan(L, U, color="#d0f2e5")
    ax.axhline(target, color="#ba4018", linestyle="--")
    for col, color in enumerate(["#164c95", "#007369", "#79899f", "#79899f"]):
        ax.plot(s, W[:, col], ".-", color=color, linewidth=1.6)
    ax.set_xticks(s[::10], ["Γ", "X", "M", "Γ"])
    ax.set(xlim=(0, s[-1]), ylim=(0, 0.8), title=f"TM     r/a = {radius:.2f}")
    ax.grid(axis="x", alpha=0.4)

axes[0].set_ylabel("Frequency  a/λ")
fig.savefig("mpb-first-bands.svg")
```

回到同一个终端执行下面两条命令。脚本会在当前目录写出 `mpb-first-bands.svg`，再次运行会更新这张图。

```bash
python first_bands.py
ls -lh mpb-first-bands.svg
```

在 WSL 中可用 `explorer.exe .` 打开当前目录，双击 SVG 放大观察。使用 PyMeep `1.33.0-beta` 时，两行结果如下，其他版本的末几位可能略有差异。

```text
r/a=0.20  shape=(31, 4)  L=0.28095  U=0.41711  width=0.13617  hit=True
r/a=0.26  shape=(31, 4)  L=0.24570  U=0.34286  width=0.09716  hit=False
```

## 3. 从数组里读出两条边

### 为什么有 31 行

波矢沿 $\Gamma\to X\to M\to\Gamma$ 走三段。`mp.interpolate(9, ...)` 在每段两个端点之间插入 9 个点。连同起点，一共有 $1+3\times10=31$ 个位置。数组行号 0、10、20、30 对应四个路径节点。起点和终点都是 $\Gamma$。横轴 `s` 是波矢坐标的累计距离，所以斜向返回的最后一段更长。

`solver.all_freqs` 的每行是一个波矢处的频率，每列是一条带。`num_bands=4` 让每一行有四个数，图中深蓝色是第一带，深绿色是第二带，灰色是另外两条带。纵轴 $a/\lambda$ 是归一化频率，$\lambda$ 为真空波长。

### 为什么带隙还在，目标却离开了

在循环内的 `W = bands(radius)` 后加上 `print(W[:, 0].argmax(), W[:, 1].argmin())` 并重新运行。两种半径都会输出 `20 10`。第一带最高点在 M，第二带最低点在 X。带边来自不同的行，所以要分别取极值。

| 半径 | 第一带最高点 $L$ | 第二带最低点 $U$ | 目标 0.38 的位置 |
|---|---:|---:|---|
| $0.20a$ | 0.28095 | 0.41711 | 低于上边缘约 0.03711，位于间隔内 |
| $0.26a$ | 0.24570 | 0.34286 | 高于上边缘约 0.03714，位于间隔外 |

两次的宽度 $U-L$ 都大于零。检验指定频率还要同时满足 $L<0.38<U$。可以把 `target` 改成 `0.30` 再跑一次。圆柱和能带都没变，虚线下移后，两次都应得到 `hit=True`。

## 4. 检查错误和适用范围

| 看到的现象 | 先检查这里 |
|---|---|
| 无法导入 `meep` 或 `mpb` | 运行 `python -c "import sys; print(sys.executable)"`，确认使用 Ubuntu 中的 `meep_env` 和 conda-forge 的 `pymeep`。脚本也不要取名 `meep.py`。 |
| 图中没有绿色间隔，或数值差得很远 | 检查 `run_tm()`、空气背景和圆柱介电常数。改成 `run_te()` 会求解另一种偏振。 |
| 输出行数不等于 31 | 检查插值参数和四个路径节点。改变插值数时，横轴刻度的步长也要改成每段新增的位置数。 |
| 算完没有弹出窗口 | 脚本直接保存 SVG。用 `pwd` 检查当前目录，再查看生成的文件。 |

这里检验的是**指定 TM 偏振在 31 个采样位置上的频率间隔**。要判断该偏振在整个布里渊区是否开隙，还需检查路径之外的波矢、局部极值和空间分辨率。要判断两种偏振共有的完整带隙，则需分别求解 TE、TM 并检查频率区间的重叠。有限器件能透过多少功率，需要再指定光源、边界和端口进行受激仿真。

本例参考 [MPB 官方 Python 教程](https://mpb.readthedocs.io/en/latest/Python_Tutorial/)的正方晶格圆柱算例，采用独立的双半径对照和绘图代码。项目常用的 TE 全胞数据有另一套材料、极化和[波矢采样设置](../概念/MPB与布里渊区.md)。

下一节[用频率数组验算带隙](从能带判断设计是否合格.md)会换成项目的 B3–B4 校准晶胞。固定几何和目标 0.471，只增加波矢，看看初步判定的覆盖为什么会消失。
