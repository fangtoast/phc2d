---
title: 公共 API 与兼容性
summary: 定义首批稳定 Python 接口、实验性导出和版本变更的验收边界。
page_type: reference
status: draft
audience: API 使用者、模型开发者与维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 6 minutes
primary_layer: L4
---

<!--
  Stable Python API and compatibility contract for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 公共 API 与兼容性

`phc2d` 的公共入口是现有子包 facade，不再新建一套平行 API。下表是首批由合约测试保护的稳定接口；出现在 `__all__` 但未列入下表的名称仍可使用，却暂不自动获得同等级别的稳定承诺。

## 首批稳定接口

| 模块 | 名称 | 用途与必要输入 |
|---|---|---|
| `phc2d.data` | `DataRepresentationSpec` | 声明 `input_repr` 与 `output_target`，并可携带网格、频带和归一化信息 |
| `phc2d.data` | `TargetSpec` | 从 `output_target` 开始声明输出合同 |
| `phc2d.data` | `ForwardDatasetBundle` | 携带 `rho`、`Wh` 和 train/validation/test 索引 |
| `phc2d.data` | `load_forward_dataset(path)` | 读取包含 `rho` 和 `Wh` 的 NPZ 正向数据 |
| `phc2d.data` | `infer_dataset_schema(path)` | 检查 NPZ 或 HDF5 的数据模式，不执行训练或求解 |
| `phc2d.models` | `ModelSpec` | 描述注册模型的名称、输入输出和能力 |
| `phc2d.models` | `list_model_specs()` | 枚举注册模型，不要求构造 Torch 模型 |
| `phc2d.models` | `build_model(name, **kwargs)` | 按规范名称和配置构造已注册模型 |
| `phc2d.forward` | `ForwardRunConfig` | 承载数据、表示、模型、训练与运行配置 |
| `phc2d.forward` | `load_forward_run_config(path)` | 从 YAML 解析并校验正向运行配置 |
| `phc2d.forward` | `run_forward_train(config_path)` | 执行配置驱动的训练并返回 run 目录 |
| `phc2d.forward` | `run_forward_eval(config_path)` | 执行配置驱动的评估并返回 run 目录 |
| `phc2d.experiments` | `ExperimentSpec` | 用 `experiment_id`、`family`、`stage` 组织实验合同 |
| `phc2d.replay` | `run_replay_mpb(config_path, *, solver_fn=None)` | 执行真实 MPB 回放；正式使用仍要求 WSL `meep_env` |

```python
from phc2d.models import build_model, list_model_specs

names = [spec.name for spec in list_model_specs()]
model = build_model(names[0])
```

实际构造和训练需要相应可选依赖；`phc2d --help`、模型列表和 catalog 审计不得因此强制导入 Torch、h5py、MPB 或 Meep。

## 稳定、实验与内部边界

正向训练和评估仍由 `phc2d.forward.run_forward_train` 和 `run_forward_eval` 进入。正向与逆向包都在调用运行入口时加载对应的 runner。EXP-INV-024 仍可从 `phc2d.inverse.generative_sample` 导入 `sample_checkpoint` 或用同名模块的 `python -m` 命令采样。维护者按[核心代码导航](核心代码导航.md)查找这些入口背后的实现。

| 分类 | 判断方式 | 变更规则 |
|---|---|---|
| Stable | 本文列出且有 `tests/test_public_api_contracts.py` 合约 | 必要参数和语义不得静默改变；变更需文档、测试和 release note |
| Experimental | 子包已导出但未列入本文，或正在形成研究合同 | 保持谨慎兼容；转为 stable 前补使用场景和合约测试 |
| Internal | 名称以 `_` 开头或只服务模块内部实现 | 可在保持公共合同的前提下重构，不作为用户入口宣传 |

0.x 不代表可以无说明地删除接口。稳定接口需要移除或破坏签名时，可行情况下至少在一个 minor 版本中提供 `DeprecationWarning`、替代入口和迁移说明；确因安全或物理正确性必须立即改变时，应在发布说明中明确原因和影响范围。

## 源码迁移后的导入与作业入口

新代码直接导入行为所在的模块。运行旧脚本、重试已提交的作业或读取早期制品时，可使用下列兼容入口。下表的路径均以 `phc2d.` 开头。

| 原路径 | 新代码使用的路径 | 保留原因 |
|---|---|---|
| `forward.official_comparison_test` | `workflows.forward.operator_comparison.evaluate` | 历史算子比较作业使用 `python -m` 启动冻结测试集评估 |
| `inverse.differentiable_feedback_gpu` | `workflows.inverse.physical_feedback.worker` | GPU worker 的启动命令已写入既有部署，新提交使用新路径 |
| `inverse.checkpoint_validation_replay` | `workflows.forward.checkpoint_validation` | 旧命令保留冻结权重、索引和容差核验；Python 计算入口在 `forward.evaluation.checkpoint_validation` |
| `forward.full_cell_metrics` | `forward.evaluation.band_metrics` | 保留已有指标函数和结果类型的导入路径 |
| `data.differentiable_fourier` | `inverse.parameterizations.fourier` | 旧导入保留 `fourier_material_weight` 的签名和 Torch 延迟加载 |
| `plotting.effective_index` | `plot.effective_index` | 旧绘图函数和包级导出可继续使用 |

退役一个旧入口前，需核对公开约定、静态导入、动态拼接的模块名、部署快照、恢复命令以及 checkpoint 中记录的类型和工厂路径。以 `python -m` 启动的历史 worker 继续保留原参数、输出和退出行为。重试和恢复沿用该次部署的提交与 worker SHA。清除仓内调用后，仍须核实排队作业和已发布接口的使用情况。

### 已退役的内部导入

与基线 `777ec252` 对照，以下七个模块仅供源码内部调用，调用方均已迁移。它们没有模块命令、类定义、文档公布的 API 或受控作业入口。下表可用于更新基于该基线编写的本地扩展。

| 原路径 | 当前实现 |
|---|---|
| `forward.training_diagnostics` | `forward.training.diagnostics` |
| `forward.full_cell_transfer_contracts` | `workflows.forward.multidomain.transfer_contracts` |
| `forward.full_cell_transfer_summary` | `workflows.forward.multidomain.transfer_summary` |
| `forward.global_local_bridge_evaluation` | `forward.evaluation.domain_comparison` |
| `inverse.differentiable_runtime` | `training.design_runtime` |
| `inverse.paired_search_contract` | `workflows.inverse.paired_search.requests` |
| `inverse.paired_search_materialization` | `workflows.inverse.paired_search.manifests` |

## 与模型及实验身份的关系

Python API 版本不替代模型身份。重构时必须分别核对：

- registry 规范名、factory 身份和 architecture fingerprint；
- checkpoint 的 state-dict schema、加载路径和验证行为；
- 数据集、split、normalizer 和 Experiment ID；
- surrogate、real-MPB replay 与物理验收的证据边界。

## 大模块调整门

拆分训练和评估模块时，为准备数据、执行单轮、恢复状态和保存权重分别指定实现位置。以全胞训练为例，公共命令进入 `phc2d.forward.training.full_cell`，维护者可从同包的 `session` 和 `fit` 分别找到训练准备与迭代。迁移条件包括旧命令行为、冻结划分与指标、checkpoint 严格加载，以及同一输入的预测对照。

本页和首批清单在项目负责人接受前为 Draft。当前合同由[公共 API 合约测试](../../tests/test_public_api_contracts.py)和[核心代码导航](核心代码导航.md)交叉核对。
