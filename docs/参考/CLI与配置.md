---
title: CLI 与配置
summary: 用命令行生成并检查一份合成数据，核对 YAML 配置如何生效，并按报错和运行产物定位问题。
page_type: reference
status: draft
audience: 复现执行者、实验维护者与自动化作者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 7 minutes
primary_layer: L4
---

# CLI 与配置

在仓库根目录运行 `python -m phc2d.cli`，命令会使用当前 Python 环境。已安装项目时也可以用 `phc2d`。下面先生成并检查一个小文件，再用正向训练配置读取它。整个过程不训练模型，也不调用 MPB 或 Meep。

## 基础入口

在已安装项目基础依赖的环境中，首次运行下面两条命令。如果目标文件已经存在，先跳过生成步骤，直接检查现有数据。

```bash
python -m phc2d.cli data make-smoke --config configs/smoke/synthetic_dataset.yaml
python -m phc2d.cli data inspect --path data/generated/phc2d_synthetic_smoke.npz
```

第一条命令读取[生成配置](../../configs/smoke/synthetic_dataset.yaml)，创建 NPZ 和同名的 `.manifest.yaml` 清单。第二条读取数据文件。二者都向标准输出写 JSON，字段名区分大小写。

| 从哪里读 | 关键字段 | 这份示例的预期结果 |
|---|---|---|
| 生成命令 | `status`、`evidence_status` | `created`、`synthetic_nonphysical_smoke` |
| 生成命令 | `rho_shape`、`Wh_shape` | `[24, 36]`、`[24, 9, 4]` |
| 检查命令 | `kind`、`wh_shape` | `npz_forward`、`[24, 9, 4]`，这里的 `wh_shape` 用小写 |
| 检查命令 | `splits` | `idx_train` 为 16、`idx_val` 为 4、`idx_test` 为 4 |
| 同名清单 | `scientific_claims_allowed`、`dataset_sha256` | 前者为 `false`，后者用于确认手头文件与清单是否对应 |

`data inspect` 列出的是文件字段和数组大小。9 个位置和 4 条能带只描述合成标签的形状。检查真实数据时还需要查物理波矢坐标、极化与频率单位。

## 配置分层

[正向示例配置](../../configs/smoke/forward_synthetic_res_mlp.yaml)的 `dataset.path` 指向刚生成的文件。在仓库根目录启动 Python，运行以下代码，可以在训练前查看解析器实际读到了什么。

```python
from phc2d.forward import load_forward_run_config

cfg = load_forward_run_config("configs/smoke/forward_synthetic_res_mlp.yaml")
resolved = cfg.to_resolved_dict()
dataset = resolved["dataset"]
print(dataset["input_repr"], dataset["output_target"])
print(dataset["k_points"], dataset["n_bands"])
print(cfg.model_name, cfg.epochs, cfg.batch_size, cfg.eval_split)
```

```text
rho_wedge Wh
9 4
res_mlp 1 4 test
```

`configs/smoke/` 中的配置用来检查接口和工作流。研究实验通过 `configs/research/` 中的具名配置记录协议。两类配置的作用取决于具体子命令。下面的优先顺序只适用于[正向配置解析器](../../src/phc2d/forward/config.py)。

| 想修改什么 | 生效规则 |
|---|---|
| 数据文件与目标形状 | 相对路径按启动命令的工作目录解析。读入 `dataset.path` 后，从文件推断 `k_points`、`n_bands` |
| 模型参数 | 先读 `model.params`，再用 `model.overrides` 中的同名键覆盖 |
| 训练轮数与学习率 | `training.max_epochs` 优先于 `training.epochs`，`training.learning_rate` 优先于 `training.lr`。学习率不随批量大小自动换算 |
| 用于评估的权重 | 非空的 `model.checkpoint_path` 优先于 `evaluation.checkpoint_path`。两者都省略时，常规 NPZ 评估会尝试查找已有检查点 |
| 运行设备 | `runtime.device` 指定运行设备，缺少时回退到 `training.device`。使用 `auto` 时还要从运行记录确认实际设备 |

对上述检查，读到 `9 4` 只能说明数据轴与示例一致。训练前还应核对文件身份和划分。训练后比较 `config.resolved.yaml` 与预期设置，在 `run.meta.json` 查运行身份。

## 按任务查命令 { #command-map }

| 任务 | 可直接运行的查询 | 真正执行时核对什么 |
|---|---|---|
| 查看命令树 | `python -m phc2d.cli --help` | 进入子命令后再加 `--help` 查看必填参数 |
| 查模型 | `python -m phc2d.cli models list` | JSON 数组中查 `name`、`input_repr`、`output_target` 与 `requires` |
| 训练和评估 | `python -m phc2d.cli forward train --help`、`python -m phc2d.cli forward eval --help` | 两者都用 `--config` 接收 YAML，完成时打印运行目录。准备明确指向权重的评估配置可参照[第一次预测](../开始/第一次正向预测.md) |
| 生成和排序 | `python -m phc2d.cli inverse sample --help`、`python -m phc2d.cli inverse rerank --help` | 生成配置、冻结代理和候选清单必须属于可配套的协议 |
| 复算候选 | `python -m phc2d.cli replay mpb --help` | 正式复算使用 WSL Ubuntu 的 `meep_env`，检查求解后端和逐例记录 |
| 查绘图与审计入口 | `python -m phc2d.cli plot --help`、`python -m phc2d.cli report --help` | 先确认所需输入是运行目录、指标文件还是文档路径 |

## 报告维护命令 { #_3 }

下面三项执行只读检查，适合在文档提交前运行。第一项核对仓库链接、页面元数据与可达性，后两项分别核对跨领域结论表和逆向实验证据索引。

```bash
python -m phc2d.cli report docs-audit --root README.md --strict
python -m phc2d.cli report result-overview --check
python -m phc2d.cli report evidence-index --domain inverse --check
```

索引过期时先检查来源页，再去掉相应命令的 `--check` 重新生成，检查修改后重新运行只读核验。模型报告另用 `python -m phc2d.cli report model-audit --help` 查看要求。`--inventory` 指向 `docs/reports/phc2d_model_inventory_v1.yaml`，`--report` 指向待审报告。在拥有原始制品的机器上可再加 `--require-source-artifacts`。严格建站与发布步骤见[维护与发布](../指南/维护与发布.md)。

## 失败时先确认 { #_4 }

| 现象 | 先查哪一处 | 如何处理 |
|---|---|---|
| `No module named phc2d` | `python -c "import sys; print(sys.executable)"` | 激活安装项目的环境，确认当前解释器能导入本仓库的 `phc2d` |
| `unrecognized arguments` | 最末级命令的 `--help` | `data inspect` 用 `--path`。本例的 `forward train` 只接收 `--config`，批量大小在 YAML 中设置 |
| `Refusing to overwrite existing smoke artifact` | NPZ 和清单中任一个已存在 | 优先复用同配置文件。明确需要替换这两份合成产物时才给生成命令加 `--overwrite` |
| `FileNotFoundError` | 当前工作目录、配置路径、`dataset.path` | 从仓库根目录运行并确认生成与读取指向同一文件 |
| 评估完成却不能复现实验 | `results.json` 的权重路径与 `metrics.json` 的 `checkpoint_loaded`、`n_eval` | 显式指定训练生成的 `model.pt`，核对模型参数和测试集编号后再比较误差 |

