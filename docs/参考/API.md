---
title: 稳定 Python API
summary: 读取合成数据，核对划分与模型契约，构建一次前向计算，再按用途查找稳定接口的签名与返回值。
page_type: reference
status: draft
audience: 数据、模型和工作流开发者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 9 minutes
primary_layer: L4
---

# 稳定 Python API

把一个新模型接入能带预测之前，先弄清三件事。数据的一行表示什么？模型接收哪种结构表示？输出的两个轴是否按波矢、能带排列？下面用一个合成数据文件逐项检查。所有形状都从文件读取，换数据时可以沿用检查方法。

## 从一条测试记录检查输入和目标

在已安装 phc2d 的仓库根目录运行。第一次使用时先生成合成 NPZ。已经按入门教程生成过同一文件的读者可以直接运行 Python 代码。

```bash
python -m phc2d.cli data make-smoke --config configs/smoke/synthetic_dataset.yaml
```

这段代码只需项目基础依赖。它读取正向配置指定的数据，检查划分能否覆盖每一行，再比较注册模型声明的输入、输出和配置是否匹配。

```python
import numpy as np
from phc2d.data import infer_dataset_schema, load_forward_dataset
from phc2d.forward import load_forward_run_config
from phc2d.models import list_model_specs

cfg = load_forward_run_config("configs/smoke/forward_synthetic_res_mlp.yaml")
schema = infer_dataset_schema(cfg.dataset_path)
data = load_forward_dataset(cfg.dataset_path)
indices = np.concatenate([data.idx_train, data.idx_val, data.idx_test])
np.testing.assert_array_equal(np.sort(indices), np.arange(data.n_samples))
assert schema["wh_shape"] == (data.n_samples, data.nk, data.nb)

spec = {entry.name: entry for entry in list_model_specs()}[cfg.model_name]
assert spec.input_repr == cfg.representation.input_repr
assert spec.output_target == cfg.representation.output_target

row = int(data.idx_test[0])
print(spec.name, spec.input_repr, spec.output_target)
print(row, data.metadata[row]["sample_id"], data.metadata[row]["split"])
print(data.rho[row].shape, data.Wh[row].shape, data.Wh.dtype)
```

```text
res_mlp rho_wedge Wh
20 synthetic-smoke-0020 test
(36,) (9, 4) float32
```

第一个测试样本在完整文件的第 20 行，行号从零开始。用 `data.Wh[0]` 会误取训练样本。这里的 36 是结构向量长度，9 和 4 分别是采样位置数和每处的能带数。合成标签仅供接口测试，不能据此推断真实的波矢坐标或频率单位。

## 让模型接收一个批次

如果已安装 PyTorch，在同一个 Python 会话继续。用索引数组取样会保留批次轴。把单个样本的形状传给模型构造函数，运行时再把整个批次送进去。

```python
import torch
from phc2d.models import build_model

model = build_model(
    cfg.model_name,
    input_shape=data.rho.shape[1:],
    output_shape=data.Wh.shape[1:],
    **cfg.model_params,
)
model.eval()
x = torch.from_numpy(data.rho[data.idx_test])
with torch.no_grad():
    prediction = model(x)
assert tuple(prediction.shape) == data.Wh[data.idx_test].shape
print(tuple(x.shape), tuple(prediction.shape))
```

输出应为 `(4, 36) (4, 9, 4)`。模型此时使用初始化权重。`eval()` 切换推理模式，`torch.no_grad()` 关闭梯度记录，两者都不会加载权重。要衡量训练后的预测误差，按[第一次正向预测](../开始/第一次正向预测.md)保存并指定检查点。

## 数据与表示

| 调用或对象 | 输入与返回值 | 使用时检查 |
|---|---|---|
| `infer_dataset_schema(path)` | 接收字符串或 `Path`，返回包含 `kind` 与 `fields` 的字典。NPZ 和 HDF5 的附加字段有区别 | 先查 `fields` 中的实际键、形状和类型。HDF5 需要 h5py，可能有分组和多种网格分辨率 |
| `load_forward_dataset(path)` | 读取含 `rho`、`Wh` 的正向 NPZ，返回 `ForwardDatasetBundle` | 两个数组转为 `float32`，划分索引转为 `int64`。全胞 HDF5 另有读取器 |
| `ForwardDatasetBundle` | 包含数组、逐行 `metadata`、数据路径及原配置文本 | 用 `n_samples`、`nk`、`nb` 取得三条轴的大小。检查 `sample_id_source` 是否为 `derived_from_index`，按行推导的编号不能独立证明跨文件同源 |
| `DataRepresentationSpec` | 必填 `input_repr` 与 `output_target`，返回输入和输出的描述对象 | 同样长度的向量也可能采用不同的空间排列。仅描述输出时用 [TargetSpec](TargetSpec.md) |

**划分缺失时为什么仍能读取？** 加载器先按行号生成约 80%、10%、10% 的默认划分，再用文件中的 `idx_train`、`idx_val`、`idx_test` 分别替换。如果只提供一部分字段，默认值和文件值可能重叠。上面的排序检查能发现重复或缺行。复现实验还要对照原始划分清单和母结构编号。

<a id="phc2ddatadatarepresentationspec"></a>

::: phc2d.data.DataRepresentationSpec
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2ddataforwarddatasetbundle"></a>

::: phc2d.data.ForwardDatasetBundle
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2ddataload_forward_dataset"></a>

::: phc2d.data.load_forward_dataset
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2ddatainfer_dataset_schema"></a>

::: phc2d.data.infer_dataset_schema
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

## 模型注册与构造

`list_model_specs()` 返回 `ModelSpec` 元组。按 `name` 选择模型，检查 `canonical_name` 和 `alias_of` 可以识别别名。构造前还可通过 `requires` 查依赖、通过 `input_layout` 区分向量与图像布局。列出注册项不会训练模型。

`build_model(name, **kwargs)` 返回对应工厂构建的模型实例。未知名称会触发 `KeyError`。当注册项的 `defaults` 非空时，工厂只接收该字典列出的键。若调整隐藏层宽度后模型没有变化，先核对 `spec.defaults.keys()` 和 `cfg.model_params` 中的拼写，再检查实际模型结构。

<a id="phc2dmodelsmodelspec"></a>

::: phc2d.models.ModelSpec
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dmodelslist_model_specs"></a>

::: phc2d.models.list_model_specs
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dmodelsbuild_model"></a>

::: phc2d.models.build_model
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

## 正向训练与评估

`load_forward_run_config(path)` 读取 YAML 和数据模式，返回 `ForwardRunConfig`。可先查看 `cfg.to_resolved_dict()` 核对参数。训练和评估两个运行入口均接收**配置文件路径**，返回运行目录的 `Path`。

| 正向 NPZ 工作流 | 在返回目录里检查什么 |
|---|---|
| `run_forward_train(config_path)` | 对本例确认 `model.pt` 已生成，并用 `config.resolved.yaml` 核对训练设置 |
| `run_forward_eval(config_path)` | 在 `results.json` 查实际权重路径，在 `metrics.json` 查 `checkpoint_loaded`、`n_eval` 和 `target_shape`。若未载入权重，不能用该误差评价训练结果 |

<a id="phc2dforwardforwardrunconfig"></a>

::: phc2d.forward.ForwardRunConfig
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dforwardload_forward_run_config"></a>

::: phc2d.forward.load_forward_run_config
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dforwardrun_forward_train"></a>

::: phc2d.forward.run_forward_train
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dforwardrun_forward_eval"></a>

::: phc2d.forward.run_forward_eval
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

## 实验声明与 MPB 回放

`ExperimentSpec` 的必填字段是实验标识 `experiment_id`、类别 `family` 和阶段 `stage`。`to_dict()` 返回可写入清单的字典。创建声明不会执行实验。

`run_replay_mpb(config_path)` 接收回放配置路径并返回运行目录。正式回放在 WSL Ubuntu 的 `meep_env` 执行。先核对 `results.json` 中的后端和目标数，再按 `replay_candidates.jsonl` 逐条核对候选编号、几何和求解条件。测试可通过仅限关键字的 `solver_fn` 注入求解函数，替身结果只验证流程。详见[已有候选的 MPB 回放](../指南/MPB回放已有候选.md)。

<a id="phc2dexperimentsexperimentspec"></a>

::: phc2d.experiments.ExperimentSpec
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

<a id="phc2dreplayrun_replay_mpb"></a>

::: phc2d.replay.run_replay_mpb
    options:
      show_root_heading: true
      heading_level: 3
      show_root_full_path: false
      separate_signature: true
      merge_init_into_class: true
      members: false

本页的签名由 mkdocstrings 读取源码生成。公开承诺和旧导入的维护周期见[公共 API 与兼容性](公共API与兼容性.md)。
