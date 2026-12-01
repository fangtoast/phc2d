---
title: TargetSpec
summary: 用 TargetSpec 声明预测目标、张量形状和物理单位，并查阅源码生成的签名。
page_type: reference
status: draft
audience: 数据和模型开发者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
---

<!--
  TargetSpec usage and source-generated API reference.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# TargetSpec

`phc2d.data.TargetSpec` 描述训练或评估使用的预测目标。下例用 `ForwardDatasetBundle` 提供的轴大小声明单个晶胞的能带频谱，轴顺序为波矢、能带。

```python
from phc2d.data import TargetSpec, load_forward_dataset

data = load_forward_dataset("path/to/te_dataset.npz")
spectrum = TargetSpec(
    output_target="Wh",
    shape=(data.nk, data.nb),
    k_points=data.nk,
    n_bands=data.nb,
    polarization="TE",
    units="a/lambda",
)
```

`spectrum` 是目标描述对象。极化和单位来自数据或求解协议，此处假定数据是 TE 极化，频率单位为 `a/λ`。若训练对目标做了额外标准化，`normalization` 记录该流程的约定，数值变换由读取这些元数据的工作流执行。

查看[类型定义](../../src/phc2d/data/target_specs.py)与[公共 API 稳定性约定](公共API与兼容性.md)。

## 参数与默认值

对全谱目标，`shape` 描述单个样本的轴，因此不含批次维度。`k_points` 记录波矢采样数，`n_bands` 记录能带数。场目标使用 `field_components` 描述分量顺序。默认值与完整字段列表由下方签名从源码生成。

::: phc2d.data.TargetSpec
    options:
      show_root_heading: true
      show_signature_annotations: true
      merge_init_into_class: true
      separate_signature: true
      members: false
