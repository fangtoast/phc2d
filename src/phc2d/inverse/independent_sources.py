"""Compatibility imports for :mod:`phc2d.workflows.inverse.independent_search.sources`."""

from phc2d.workflows.inverse.independent_search.sources import (
    collect_inverse_exclusions as collect_inverse_exclusions,
    main as main,
    select_heldout_sources as select_heldout_sources,
    validate_frozen_method_lock as validate_frozen_method_lock,
    write_heldout_sources as write_heldout_sources,
)


if __name__ == "__main__":
    main()
