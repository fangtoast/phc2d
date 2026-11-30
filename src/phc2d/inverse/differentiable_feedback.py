"""Compatibility exports from phc2d.workflows.inverse.physical_feedback.proposal.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.inverse.feedback.proposal import propose_corrected_design
from phc2d.workflows.inverse.physical_feedback.proposal import (
    main,
)

__all__ = [
    "propose_corrected_design",
    "main",
]

if __name__ == "__main__":
    main()
