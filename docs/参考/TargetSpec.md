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

`phc2d.data.TargetSpec` 描述训练或评估使用的预测目标。下面的示例声明一份 TE 能带频谱，并用 `a/λ` 表示归一化频率。若数据集提供了采样点数与频带数，可从它的元数据填入 `k_points` 和 `n_bands`。

```python
from phc2d.data import TargetSpec

spectrum = TargetSpec(output_target="Wh", polarization="TE", units="a/lambda")
```

查看[类型定义](../../src/phc2d/data/target_specs.py)与[公共 API 稳定性约定](公共API与兼容性.md)。

## 参数与默认值

::: phc2d.data.TargetSpec
    options:
      show_root_heading: true
      show_signature_annotations: true
      merge_init_into_class: true
      separate_signature: true
      members: false
