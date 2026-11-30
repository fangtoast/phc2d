"""Compatibility imports for phc2d.workflows.inverse.physical_feedback.dispatch."""

from phc2d.workflows.inverse.physical_feedback.dispatch import (
    Dispatch as Dispatch,
    FeedbackDispatchState as FeedbackDispatchState,
    begin_dispatch as begin_dispatch,
    mark_submission_unknown as mark_submission_unknown,
    confirm_submission as confirm_submission,
    resolve_unstarted as resolve_unstarted,
    record_robust_result as record_robust_result,
    record_terminal_failure as record_terminal_failure,
    settle_dispatch as settle_dispatch,
    restore_feedback_dispatch as restore_feedback_dispatch,
    FeedbackCampaignState as FeedbackCampaignState,
    apply_campaign_event as apply_campaign_event,
    restore_feedback_campaign as restore_feedback_campaign,
)
