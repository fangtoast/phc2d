"""Representation-agnostic DDPM utilities for C05."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class ConditionSpec:
    """Schema for the five physical condition fields used by C05."""

    continuous_fields: tuple[str, ...] = ("target_frequency", "target_gap")
    categorical_fields: tuple[str, ...] = (
        "lower_band_index",
        "polarization",
        "objective_type",
    )

    @property
    def fields(self) -> tuple[str, ...]:
        return self.continuous_fields + self.categorical_fields


class ConditionVectorizer:
    """Convert named physical conditions to a fixed tensor representation."""

    def __init__(
        self,
        *,
        spec: ConditionSpec | None = None,
        category_values: Mapping[str, tuple[str, ...]] | None = None,
        continuous_mean: Mapping[str, float] | None = None,
        continuous_scale: Mapping[str, float] | None = None,
    ) -> None:
        self.spec = spec or ConditionSpec()
        self.category_values = {
            key: tuple(values)
            for key, values in (category_values or {}).items()
        }
        self.continuous_mean = {key: float(value) for key, value in (continuous_mean or {}).items()}
        self.continuous_scale = {key: float(value) for key, value in (continuous_scale or {}).items()}
        for field in self.spec.categorical_fields:
            if field not in self.category_values:
                self.category_values[field] = tuple()
        self.output_dim = len(self.spec.continuous_fields) + sum(
            max(1, len(self.category_values[field])) for field in self.spec.categorical_fields
        )

    def _mapping_vector(self, condition: Mapping[str, Any]) -> list[float]:
        values: list[float] = []
        for field in self.spec.continuous_fields:
            if field not in condition:
                raise ValueError(f"condition is missing required field {field!r}")
            scale = self.continuous_scale.get(field, 1.0)
            if scale == 0.0:
                raise ValueError(f"continuous scale for {field!r} must be non-zero")
            values.append((float(condition[field]) - self.continuous_mean.get(field, 0.0)) / scale)
        for field in self.spec.categorical_fields:
            if field not in condition:
                raise ValueError(f"condition is missing required field {field!r}")
            choices = self.category_values[field]
            if not choices:
                values.append(float(condition[field]))
                continue
            token = str(condition[field])
            if token not in choices:
                raise ValueError(f"unknown {field} value {token!r}, expected one of {choices}")
            values.extend(1.0 if index == choices.index(token) else 0.0 for index in range(len(choices)))
        return values

    def encode(self, condition: Any, *, torch: Any, device: Any | None = None, dtype: Any | None = None) -> Any:
        if isinstance(condition, Mapping):
            values = [self._mapping_vector(condition)]
        elif isinstance(condition, (list, tuple)) and condition and isinstance(condition[0], Mapping):
            values = [self._mapping_vector(item) for item in condition]
        else:
            tensor = torch.as_tensor(condition, device=device, dtype=dtype or torch.float32)
            if tensor.ndim != 2 or tensor.shape[1] != self.output_dim:
                raise ValueError(f"encoded condition must have shape (batch, {self.output_dim})")
            return tensor
        return torch.as_tensor(values, device=device, dtype=dtype or torch.float32)


@dataclass(frozen=True)
class DiffusionModelConfig:
    """Small construction contract for the public diffusion wrapper."""

    model_name: str = "periodic_conditional_ddpm_grid"
    model_params: Mapping[str, Any] | None = None


class DiffusionModel:
    """Lazy wrapper exposing the model x_t, timestep, condition API."""

    def __init__(self, config: DiffusionModelConfig | Mapping[str, Any] | None = None, **kwargs: Any):
        from phc2d.models import build_model

        if config is None:
            config = DiffusionModelConfig()
        if isinstance(config, Mapping):
            model_name = str(config.get("model_name", config.get("name", "periodic_conditional_ddpm_grid")))
            parameters = dict(config.get("model_params", config.get("params", {})) or {})
        else:
            model_name = str(config.model_name)
            parameters = dict(config.model_params or {})
        parameters.update(kwargs)
        self.module = build_model(model_name, **parameters)
        self.model_name = model_name

    def __call__(self, x_t: Any, timestep: Any, condition: Any) -> Any:
        return self.module(x_t, timestep, condition)

    def forward(self, x_t: Any, timestep: Any, condition: Any) -> Any:
        return self(x_t, timestep, condition)

    def to(self, *args: Any, **kwargs: Any) -> "DiffusionModel":
        self.module.to(*args, **kwargs)
        return self

    def parameters(self) -> Any:
        return self.module.parameters()


class NoiseScheduler:
    """DDPM forward and reverse process with epsilon prediction."""

    def __init__(
        self,
        *,
        num_train_timesteps: int = 1000,
        beta_start: float = 1.0e-4,
        beta_end: float = 2.0e-2,
        schedule: str = "linear",
        device: Any | None = None,
        torch: Any | None = None,
    ) -> None:
        if torch is None:
            import torch as torch_module

            torch = torch_module
        if int(num_train_timesteps) < 2:
            raise ValueError("num_train_timesteps must be at least 2")
        if not 0.0 < float(beta_start) < float(beta_end) < 1.0:
            raise ValueError("beta schedule must satisfy 0 < beta_start < beta_end < 1")
        self.torch = torch
        self.num_train_timesteps = int(num_train_timesteps)
        if schedule == "linear":
            self.betas = torch.linspace(float(beta_start), float(beta_end), self.num_train_timesteps, device=device)
        elif schedule == "cosine":
            steps = torch.arange(self.num_train_timesteps + 1, device=device, dtype=torch.float64)
            cumulative = torch.cos(((steps / self.num_train_timesteps + 0.008) / 1.008) * (torch.pi / 2)) ** 2
            cumulative = cumulative / cumulative[0]
            self.betas = torch.clamp(1.0 - cumulative[1:] / cumulative[:-1], max=0.999).float()
        else:
            raise ValueError(f"unsupported noise schedule: {schedule}")
        self.alphas = 1.0 - self.betas
        self.alpha_bars = torch.cumprod(self.alphas, dim=0)
        self.sqrt_alpha_bars = torch.sqrt(self.alpha_bars)
        self.sqrt_one_minus_alpha_bars = torch.sqrt(1.0 - self.alpha_bars)

    def _extract(self, values: Any, timestep: Any, shape: tuple[int, ...], *, device: Any | None = None) -> Any:
        target_device = device if device is not None else values.device
        timestep = timestep.to(device=target_device, dtype=self.torch.long)
        values = values.to(device=target_device)
        selected = values.gather(0, timestep)
        return selected.reshape((timestep.shape[0],) + (1,) * (len(shape) - 1))

    def q_sample(self, x0: Any, timestep: Any, noise: Any | None = None) -> tuple[Any, Any]:
        if noise is None:
            noise = self.torch.randn_like(x0)
        sqrt_alpha = self._extract(self.sqrt_alpha_bars, timestep, tuple(x0.shape), device=x0.device)
        sqrt_noise = self._extract(self.sqrt_one_minus_alpha_bars, timestep, tuple(x0.shape), device=x0.device)
        return sqrt_alpha * x0 + sqrt_noise * noise, noise

    def predict_x0(self, predicted_noise: Any, timestep: Any, sample: Any, *, clip: bool = False) -> Any:
        """Reconstruct the current clean estimate for optional physical guidance."""

        alpha_bar = self._extract(self.alpha_bars, timestep, tuple(sample.shape), device=sample.device)
        x0 = (sample - self.torch.sqrt(1.0 - alpha_bar) * predicted_noise) / self.torch.sqrt(alpha_bar)
        return self.torch.clamp(x0, -1.0, 1.0) if clip else x0

    def epsilon_from_x0(self, x0: Any, timestep: Any, sample: Any) -> Any:
        """Convert a guided clean estimate back to epsilon parameterization."""

        alpha_bar = self._extract(self.alpha_bars, timestep, tuple(sample.shape), device=sample.device)
        return (sample - self.torch.sqrt(alpha_bar) * x0) / self.torch.sqrt(1.0 - alpha_bar).clamp_min(1.0e-12)

    def step(self, predicted_noise: Any, timestep: Any, sample: Any, *, generator: Any | None = None,
             clip_x0: bool = False, variance_type: str = "fixed_large") -> Any:
        if variance_type not in {"fixed_large", "posterior", "posterior_mean"}:
            raise ValueError(f"unsupported variance_type: {variance_type}")
        timestep = timestep.to(device=sample.device, dtype=self.torch.long)
        beta = self._extract(self.betas, timestep, tuple(sample.shape), device=sample.device)
        alpha = self._extract(self.alphas, timestep, tuple(sample.shape), device=sample.device)
        alpha_bar = self._extract(self.alpha_bars, timestep, tuple(sample.shape), device=sample.device)
        previous_timestep = self.torch.clamp(timestep - 1, min=0)
        previous_alpha_bar = self._extract(self.alpha_bars, previous_timestep, tuple(sample.shape), device=sample.device)
        previous_alpha_bar = self.torch.where(
            (timestep == 0).reshape((timestep.shape[0],) + (1,) * (sample.ndim - 1)),
            self.torch.ones_like(previous_alpha_bar), previous_alpha_bar,
        )
        if clip_x0:
            x0 = self.predict_x0(predicted_noise, timestep, sample, clip=True)
            mean = (self.torch.sqrt(previous_alpha_bar) * beta * x0
                    + self.torch.sqrt(alpha) * (1.0 - previous_alpha_bar) * sample) / (1.0 - alpha_bar)
            mean = self.torch.where(
                (timestep == 0).reshape((timestep.shape[0],) + (1,) * (sample.ndim - 1)), x0, mean,
            )
        else:
            mean = (sample - beta * predicted_noise / self.torch.sqrt(1.0 - alpha_bar)) / self.torch.sqrt(alpha)
        if variance_type == "posterior_mean":
            return mean
        noise = self.torch.randn(sample.shape, generator=generator, device=sample.device, dtype=sample.dtype)
        nonzero = (timestep > 0).to(dtype=sample.dtype).reshape((sample.shape[0],) + (1,) * (sample.ndim - 1))
        variance = beta if variance_type == "fixed_large" else beta * (1.0 - previous_alpha_bar) / (1.0 - alpha_bar)
        return mean + nonzero * self.torch.sqrt(variance) * noise


def diffusion_loss(predicted_noise: Any, target_noise: Any, *, reduction: str = "mean") -> Any:
    """Compute the epsilon-prediction loss independently of the model."""

    import torch.nn.functional as functional

    if predicted_noise.shape != target_noise.shape:
        raise ValueError("predicted_noise and target_noise must have the same shape")
    return functional.mse_loss(predicted_noise, target_noise, reduction=reduction)


def classifier_free_guidance(
    conditional_prediction: Any,
    unconditional_prediction: Any,
    *,
    guidance_scale: float,
) -> Any:
    if conditional_prediction.shape != unconditional_prediction.shape:
        raise ValueError("conditional and unconditional predictions must have the same shape")
    scale = float(guidance_scale)
    return unconditional_prediction + scale * (conditional_prediction - unconditional_prediction)


class DiffusionSampler:
    """Reverse sampler with optional classifier-free guidance."""

    def __init__(self, scheduler: NoiseScheduler):
        self.scheduler = scheduler

    def sample(
        self,
        *,
        model: Any,
        condition: Any,
        shape: tuple[int, int, int, int] | None = None,
        num_samples: int | None = None,
        guidance_scale: float = 1.0,
        seed: int | None = None,
        device: Any | None = None,
        clip_x0: bool = False,
        variance_type: str = "fixed_large",
        trajectory_callback: Any | None = None,
        guidance_callback: Any | None = None,
        initial_state: Any | None = None,
        start_timestep: int | None = None,
        generator: Any | None = None,
    ) -> Any:
        """Sample from noise, or resume from x_t using the supplied random stream."""
        torch = self.scheduler.torch
        if (initial_state is None) != (start_timestep is None):
            raise ValueError("initial_state and start_timestep must be provided together")
        if initial_state is not None:
            if not isinstance(start_timestep, int) or not 0 <= start_timestep < self.scheduler.num_train_timesteps:
                raise ValueError("start_timestep outside the diffusion schedule")
            if shape is not None and tuple(shape) != tuple(initial_state.shape):
                raise ValueError("shape must match initial_state")
            shape = tuple(initial_state.shape)
        if shape is None:
            module = getattr(model, "module", model)
            input_shape = getattr(module, "input_shape", None)
            if input_shape is None:
                raise ValueError("shape is required when model has no input_shape metadata")
            shape = (int(condition.shape[0] if num_samples is None else num_samples), *tuple(int(value) for value in input_shape))
        if len(shape) < 2:
            raise ValueError("shape must contain a batch dimension and at least one state dimension")
        batch = int(shape[0] if num_samples is None else num_samples)
        if initial_state is not None and batch != shape[0]:
            raise ValueError("num_samples must match initial_state")
        if condition.shape[0] == 1 and batch > 1:
            condition = condition.expand(batch, -1)
        if condition.shape[0] != batch:
            raise ValueError("condition batch size must match num_samples")
        if device is None:
            device = condition.device
        if seed is not None and generator is not None:
            raise ValueError("provide either seed or generator")
        if generator is None:
            generator = torch.Generator(device=str(device))
        if seed is not None:
            generator.manual_seed(int(seed))
        if initial_state is None:
            sample = torch.randn(shape, generator=generator, device=device, dtype=condition.dtype)
            start_timestep = self.scheduler.num_train_timesteps - 1
        else:
            sample = initial_state.to(device=device, dtype=condition.dtype)
        if trajectory_callback is not None:
            trajectory_callback(start_timestep + 1, sample.detach())
        unconditional = torch.zeros_like(condition)
        for index in range(start_timestep, -1, -1):
            timestep = torch.full((batch,), index, device=device, dtype=torch.long)
            conditional_prediction = model(sample, timestep, condition)
            if float(guidance_scale) == 0.0:
                prediction = model(sample, timestep, unconditional)
            elif float(guidance_scale) == 1.0:
                prediction = conditional_prediction
            else:
                unconditional_prediction = model(sample, timestep, unconditional)
                prediction = classifier_free_guidance(
                    conditional_prediction,
                    unconditional_prediction,
                    guidance_scale=float(guidance_scale),
                )
            if guidance_callback is not None:
                clean_estimate = self.scheduler.predict_x0(prediction, timestep, sample, clip=clip_x0)
                guided_estimate = guidance_callback(clean_estimate, timestep)
                if guided_estimate.shape != clean_estimate.shape:
                    raise ValueError("guidance callback must preserve the x0 shape")
                if guided_estimate is not clean_estimate:
                    if clip_x0:
                        guided_estimate = torch.clamp(guided_estimate, -1.0, 1.0)
                    prediction = self.scheduler.epsilon_from_x0(guided_estimate, timestep, sample)
            sample = self.scheduler.step(prediction, timestep, sample, generator=generator,
                                         clip_x0=clip_x0, variance_type=variance_type)
            if trajectory_callback is not None:
                trajectory_callback(index, sample.detach())
        return sample


def vae_loss(
    reconstruction: Any,
    target: Any,
    mean: Any,
    logvar: Any,
    *,
    beta: float = 1.0,
    from_logits: bool = False,
) -> tuple[Any, Any, Any]:
    import torch.nn.functional as functional

    loss_fn = functional.binary_cross_entropy_with_logits if from_logits else functional.binary_cross_entropy
    reconstruction_loss = loss_fn(reconstruction, target, reduction="mean")
    kl = -0.5 * (1.0 + logvar - mean.pow(2) - logvar.exp()).mean()
    return reconstruction_loss + float(beta) * kl, reconstruction_loss, kl


def mdn_negative_log_likelihood(target: Any, parameters: Mapping[str, Any]) -> Any:
    import torch

    means = parameters["means"]
    scales = parameters["log_scales"].exp().clamp_min(1.0e-6)
    logits = parameters["logits"]
    target = target.unsqueeze(1)
    normal_log_prob = -0.5 * (((target - means) / scales) ** 2 + 2.0 * scales.log() + torch.log(torch.tensor(2.0 * torch.pi, device=target.device)))
    component_log_prob = normal_log_prob.sum(dim=-1) + torch.log_softmax(logits, dim=-1)
    return -torch.logsumexp(component_log_prob, dim=-1).mean()


def flow_nll(latent: Any, logdet: Any) -> Any:
    import torch

    log_base = -0.5 * (latent.pow(2) + torch.log(torch.tensor(2.0 * torch.pi, device=latent.device))).sum(dim=1)
    return -(log_base + logdet).mean()


def parameter_count(model: Any, *, trainable_only: bool = False) -> int:
    parameters = model.parameters()
    return int(
        sum(
            int(parameter.numel())
            for parameter in parameters
            if not trainable_only or bool(parameter.requires_grad)
        )
    )
