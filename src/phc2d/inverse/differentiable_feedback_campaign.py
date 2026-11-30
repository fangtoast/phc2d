"""Compatibility exports from phc2d.workflows.inverse.physical_feedback.run.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from phc2d.workflows.inverse.physical_feedback.run import (
    prepare_round_configuration,
    advance_feedback_arm,
    run_feedback_arm_round,
    initialize_feedback_arms,
    main,
)

__all__ = [
    "prepare_round_configuration",
    "advance_feedback_arm",
    "run_feedback_arm_round",
    "initialize_feedback_arms",
    "main",
]

if __name__ == "__main__":
    main()
