"""Compatibility exports for :mod:`phc2d.workflows.forward.operator_comparison.audit`."""

from phc2d.data.full_cell_mixed import file_sha256 as file_digest
from phc2d.workflows.forward.operator_comparison.audit import (
    EXTERNAL_DIGESTS as EXTERNAL_DIGESTS,
    audit_cell as audit_cell,
    audit_suite as audit_suite,
    main as main,
)


if __name__ == "__main__":
    main()
