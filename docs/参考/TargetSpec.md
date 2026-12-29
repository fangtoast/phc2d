---
title: TargetSpec
summary: 区分单样本与批次形状，声明全谱目标，按轴检查带边，并记录频率单位与归一化约定。
page_type: reference
status: draft
audience: 数据和模型开发者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 5 minutes
primary_layer: L4
---

# TargetSpec

`phc2d.data.TargetSpec` 记录一条监督标签或评估目标的含义。全谱任务中，一条标签是一个晶胞在各波矢处的频率矩阵。若一个批次的形状为 `(4, 9, 4)`，目标形状应写为 `(9, 4)`。最左边的 4 表示这次取了几个晶胞，最后的 4 表示每个波矢处有几条能带。

## 参数与默认值

构造函数返回一个冻结的数据类实例，只有 `output_target` 必填。其余字段让下游程序知道如何解释数组。下面的类型来自[目标定义](../../src/phc2d/data/target_specs.py)。

| 参数 | 类型与默认值 | 应当填写什么 |
|---|---|---|
| `output_target` | `OutputTarget`，必填 | 全谱用 `Wh`，按给定波矢查询用 `band_query`，带隙描述量用 `gap_descriptors` |
| `shape` | `tuple[int, ...] 或 None`，默认 `None` | 单个样本的形状，保留数据协议规定的轴顺序 |
| `k_points` | `int 或 None`，默认 `None` | 波矢采样数。具体坐标、路径顺序和重复端点要查数据文件或路径清单 |
| `n_bands` | `int 或 None`，默认 `None` | 每个波矢保存的能带数。截取部分能带时还要记录原始带号 |
| `polarization` | `str 或 None`，默认 `None` | 依求解协议填写，例如 `TE` 或 `TM`。缺少来源时保留未知 |
| `field_components` | `tuple[str, ...]`，默认 `()` | 场分量的存储顺序。全谱任务留空 |
| `units` | `str 或 None`，默认 `None` | 数据的单位或无量纲约定，例如归一化频率 `a/lambda` |
| `normalization` | `dict[str, Any]`，每个实例默认一个空字典 | 工作流采用的缩放方法和变换参数。构造对象时数值保持原样 |

场目标可以声明为 `near_field_te`、`near_field_tm` 或 `near_field_te_tm`，其余类型包括 `scalar_fom` 和 `multi_task`。类型注解列出可表达的目标，具体模型的支持范围还要查模型注册信息和数据转换实现。

## 用一条频谱检查轴顺序

下面的 Python 示例可以独立运行。为便于手算，假设一个 TE 晶胞的前三条能带只在两个位置取样，频率以晶格常数与真空波长之比 $a/\lambda$ 表示。表中的数值是构造的教学数据。

```python
import numpy as np
from phc2d.data import TargetSpec

# 每一行是一个波矢，每一列是一条带。最外层只有一个晶胞。
batch = np.array([[[0.20, 0.37, 0.52],
                   [0.24, 0.35, 0.55]]])
target = TargetSpec(
    output_target="Wh",
    shape=batch.shape[1:],
    k_points=2,
    n_bands=3,
    polarization="TE",
    units="a/lambda",
)
assert target.shape == (target.k_points, target.n_bands)
assert batch.ndim == 3 and batch.shape[1:] == target.shape
assert np.all(np.diff(batch, axis=-1) >= 0)

spectrum = batch[0]
lower = spectrum[:, 0].max()
upper = spectrum[:, 1].min()
print(target.shape, target.units)
print(f"{lower:.2f} < 0.30 < {upper:.2f}", lower < 0.30 < upper)
```

```text
(2, 3) a/lambda
0.24 < 0.30 < 0.35 True
```

这里取第一带的最大值 0.24 和第二带的最小值 0.35。目标 0.30 严格落在两个带边之间。如果只读第一行，得到的区间会扩大成 0.20 到 0.37，误把其他采样点已经排除的频率也算进去。即使两行都检查过，判断仍只覆盖这两个采样点。

换成实际 NPZ 时，可以用 `data.Wh[row]` 取得一个样本，用 `(data.nk, data.nb)` 声明形状。[Python API 的读取示例](API.md)给出了完整代码。该示例的合成数据没有物理极化和频率协议，应保留 `polarization=None` 和 `units=None`。

## 哪些错误需要调用方检查

- **形状填反但构造成功。** `TargetSpec` 没有运行时交叉校验。上例显式比较了目标形状和已知采样数。当两轴长度相同时，形状检查也会漏掉转置，需要与一个已知波矢的原始谱逐列核对。
- **同一带的数值总差一个倍率。** 对使用角频率 $\omega$ 的协议，$a/\lambda=\omega a/(2\pi c)$，其中 $c$ 为真空光速。先把预测值和标签恢复到相同单位，再计算误差。
- **带边看起来交叉。** 如果各带使用不同均值和标准差，先按工作流的训练集统计量反标准化。对 $z=(y-\mu)/\sigma$，恢复公式为 $y=z\sigma+\mu$。直接在标准化值上比较不同能带会改变大小关系。
- **需要指定工作频率和带对。** 这些字段属于逆向设计请求。这里的 `TargetSpec` 只描述输出量。两类对象的字段可以在同一份[类型定义](../../src/phc2d/data/target_specs.py)中对照。

## 源码签名

::: phc2d.data.TargetSpec
    options:
      show_root_heading: true
      show_signature_annotations: true
      merge_init_into_class: true
      separate_signature: true
      members: false
