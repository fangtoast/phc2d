"""Compatibility imports for :mod:`phc2d.inverse.generative.band_sampling`."""

from phc2d.inverse.generative.band_sampling import (
    main as main,
    render_prior_progress as render_prior_progress,
    sample_candidates as sample_candidates,
    sample_conditioned_batch as sample_conditioned_batch,
)


if __name__ == "__main__":
    main()
