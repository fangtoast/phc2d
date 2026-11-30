"""Legacy imports for frozen fields."""

from phc2d.workflows.data.gap_replay.frozen_fields import (
    prepare_frozen_fields as prepare,
    frozen_fields_main as main,
)

__all__ = ["prepare", "main"]


if __name__ == "__main__":
    main()
