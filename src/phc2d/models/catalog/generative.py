"""C05 generative model catalog entries."""

from __future__ import annotations

from typing import Any

from phc2d.models.registry import ModelFactory, ModelSpec


def _build_standard_conditional_ddpm_grid(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_standard_conditional_ddpm_grid

    return build_standard_conditional_ddpm_grid(**kwargs)


def _build_periodic_conditional_ddpm_grid(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_periodic_conditional_ddpm_grid

    return build_periodic_conditional_ddpm_grid(**kwargs)


def _build_patch_dit(**kwargs: Any) -> Any:
    from phc2d.models.generative.transformer import ConditionalPatchDiT

    return ConditionalPatchDiT(lattice=False, **kwargs)


def _build_lattice_relative_dit(**kwargs: Any) -> Any:
    from phc2d.models.generative.transformer import ConditionalPatchDiT

    return ConditionalPatchDiT(lattice=True, **kwargs)


def _build_periodic_seam_dit(**kwargs: Any) -> Any:
    from phc2d.models.generative.transformer import PeriodicSeamDiT

    return PeriodicSeamDiT(**kwargs)


def _dit_spec(name: str, lattice: bool) -> tuple[str, ModelFactory, ModelSpec]:
    factory = _build_lattice_relative_dit if lattice else _build_patch_dit
    return name, factory, ModelSpec(
        name=name, family="diffusion", input_repr="binary_mask_or_sdf_grid+physical_condition",
        output_target="grid_noise", supports_variable_grid=True, input_layout="image", requires=("torch",),
        defaults=dict(input_shape=(1, 32, 32), condition_dim=8, patch_size=8, width=96, depth=4, heads=4,
                      patch_halo=0, spectral_readout=None),
        source="ICCV 2023 DiT adaptation" if not lattice else "DiT with reciprocal-lattice relative attention bias",
    )


def _build_conditional_vae_grid(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_conditional_vae_grid

    return build_conditional_vae_grid(**kwargs)


def _build_conditional_gan_grid(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_conditional_gan_grid

    return build_conditional_gan_grid(**kwargs)


def _build_mdn_parametric(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_mdn_parametric

    return build_mdn_parametric(**kwargs)


def _build_cinn_parametric(**kwargs: Any) -> Any:
    from phc2d.models.generative import build_cinn_parametric

    return build_cinn_parametric(**kwargs)


for _factory in (
    _build_standard_conditional_ddpm_grid,
    _build_periodic_conditional_ddpm_grid,
    _build_conditional_vae_grid,
    _build_conditional_gan_grid,
    _build_mdn_parametric,
    _build_cinn_parametric,
):
    _factory.__phc2d_factory_identity__ = f"phc2d.models.registry.{_factory.__name__}"


def model_specs() -> tuple[tuple[str, ModelFactory, ModelSpec], ...]:
    grid_defaults = {
        "input_shape": (1, 32, 32),
        "condition_dim": 8,
        "base_channels": 32,
        "depth": 3,
        "time_embedding_dim": 128,
        "use_attention": False,
        "use_fourier": False,
        "output_activation": "identity",
    }
    return (
        _dit_spec("conditional_patch_dit", False),
        _dit_spec("lattice_relative_dit", True),
        (
            "periodic_seam_dit",
            _build_periodic_seam_dit,
            ModelSpec(
                name="periodic_seam_dit", family="diffusion",
                input_repr="periodic_binary_mask_or_sdf_grid+physical_condition",
                output_target="grid_noise", supports_variable_grid=True, input_layout="image", requires=("torch",),
                defaults=dict(input_shape=(1, 32, 32), condition_dim=8, patch_size=8, width=96, depth=4, heads=4),
                source="Patch DiT with residual toroidal convolutional readout",
            ),
        ),
        (
            "standard_conditional_ddpm_grid",
            _build_standard_conditional_ddpm_grid,
            ModelSpec(
                name="standard_conditional_ddpm_grid",
                family="diffusion",
                input_repr="binary_mask_or_sdf_grid+physical_condition",
                output_target="grid_noise",
                supports_variable_grid=True,
                input_layout="image",
                requires=("torch",),
                defaults=grid_defaults,
                source="DDPM / Improved DDPM paper-inspired conditional U-Net baseline",
            ),
        ),
        (
            "periodic_conditional_ddpm_grid",
            _build_periodic_conditional_ddpm_grid,
            ModelSpec(
                name="periodic_conditional_ddpm_grid",
                family="diffusion",
                input_repr="periodic_binary_mask_or_sdf_grid+physical_condition",
                output_target="grid_noise",
                supports_variable_grid=True,
                input_layout="image",
                requires=("torch",),
                defaults=grid_defaults,
                source="C05 project-native periodic residual U-Net diffusion proposal",
            ),
        ),
        (
            "conditional_vae_grid",
            _build_conditional_vae_grid,
            ModelSpec(
                name="conditional_vae_grid",
                family="conditional_vae",
                input_repr="binary_mask_or_sdf_grid+physical_condition",
                output_target="grid_structure",
                supports_variable_grid=True,
                input_layout="image",
                requires=("torch",),
                defaults={
                    "input_shape": (1, 32, 32),
                    "condition_dim": 8,
                    "latent_dim": 32,
                    "base_channels": 32,
                    "depth": 2,
                },
                source="Tang et al. 2020 paper-inspired convolutional CVAE adaptation",
            ),
        ),
        (
            "conditional_gan_grid",
            _build_conditional_gan_grid,
            ModelSpec(
                name="conditional_gan_grid",
                family="conditional_gan",
                input_repr="binary_mask_or_sdf_grid+physical_condition",
                output_target="grid_structure",
                supports_variable_grid=True,
                input_layout="image",
                requires=("torch",),
                defaults={
                    "input_shape": (1, 32, 32),
                    "condition_dim": 8,
                    "latent_dim": 32,
                    "base_channels": 32,
                    "depth": 2,
                },
                source="Christensen et al. 2020 cGAN-inspired grid adaptation",
            ),
        ),
        (
            "mdn_parametric",
            _build_mdn_parametric,
            ModelSpec(
                name="mdn_parametric",
                family="mixture_density",
                input_repr="physical_condition",
                output_target="continuous_structure_parameters",
                input_layout="flat",
                requires=("torch",),
                defaults={
                    "condition_dim": 8,
                    "output_dim": 36,
                    "hidden_dim": 256,
                    "depth": 3,
                    "mixture_components": 8,
                },
                source="Unni et al. 2020 MDN-inspired continuous inverse adaptation",
            ),
        ),
        (
            "cinn_parametric",
            _build_cinn_parametric,
            ModelSpec(
                name="cinn_parametric",
                family="normalizing_flow",
                input_repr="physical_condition",
                output_target="continuous_structure_parameters",
                input_layout="flat",
                requires=("torch",),
                defaults={
                    "condition_dim": 8,
                    "output_dim": 36,
                    "hidden_dim": 256,
                    "depth": 6,
                },
                source="Frising et al. 2022 cINN-inspired parametric adaptation",
            ),
        ),
    )
