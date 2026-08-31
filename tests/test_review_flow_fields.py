"""Field-level assertions for review-flow and group-level work item support.

The parsing suite only checks fixture -> event type; these tests pin the
fields consumers depend on: reviewer state enrichment, assignee/reviewer
change arrays, note discussion ids, and project-less group-level events.
"""

import pytest

from pydantic_gitlab_webhooks.events import IssueEvent, IssueNoteEvent, MergeRequestEvent


@pytest.mark.parametrize("event_body", ["mr-update-reviewers"], indirect=True)
def test_reviewers_carry_review_flow_state(event_body):
    event = MergeRequestEvent.model_validate(event_body)
    assert event.reviewers is not None
    assert event.reviewers[0].state == "unreviewed"
    assert event.reviewers[0].re_requested is False


@pytest.mark.parametrize("event_body", ["mr-update-reviewers"], indirect=True)
def test_mr_changes_carry_assignee_and_reviewer_arrays(event_body):
    event = MergeRequestEvent.model_validate(event_body)
    assert event.changes is not None
    assert event.changes.reviewers is not None
    assert event.changes.reviewers.previous == []
    assert event.changes.reviewers.current[0].username == "rreviewer"
    assert event.changes.reviewers.current[0].state == "unreviewed"
    assert event.changes.assignees is not None
    assert event.changes.assignees.previous[0].username == "aassignee"
    assert event.changes.assignees.current == []


@pytest.mark.parametrize("event_body", ["issue-update-assignees"], indirect=True)
def test_issue_changes_carry_assignee_arrays(event_body):
    event = IssueEvent.model_validate(event_body)
    assert event.changes is not None
    assert event.changes.assignees is not None
    assert event.changes.assignees.previous == []
    assert event.changes.assignees.current[0].username == "aassignee"


@pytest.mark.parametrize("event_body", ["work-item-group-level"], indirect=True)
def test_group_level_work_item_has_no_project(event_body):
    event = IssueEvent.model_validate(event_body)
    assert event.object_kind == "work_item"
    assert event.project is None
    assert event.object_attributes.project_id is None


@pytest.mark.parametrize("event_body", ["issue-comment-group-level"], indirect=True)
def test_group_level_note_has_no_project_but_a_discussion(event_body):
    event = IssueNoteEvent.model_validate(event_body)
    assert event.project is None
    assert event.project_id is None
    assert event.object_attributes.discussion_id == "6ba60d21b8a10d3c1c58a2a9d6a4e0e2e8c4b8d2"


@pytest.mark.parametrize("event_body", ["issue-comment"], indirect=True)
def test_notes_without_discussion_id_still_parse(event_body):
    event = IssueNoteEvent.model_validate(event_body)
    assert event.object_attributes.discussion_id is None


@pytest.mark.parametrize("event_body", ["mr"], indirect=True)
def test_merge_request_attrs_carry_url(event_body):
    event = MergeRequestEvent.model_validate(event_body)
    assert str(event.object_attributes.url) == "http://example.com/diaspora/merge_requests/1"


@pytest.mark.parametrize("event_body", ["issue"], indirect=True)
def test_issue_attrs_carry_url(event_body):
    event = IssueEvent.model_validate(event_body)
    assert str(event.object_attributes.url) == "http://example.com/diaspora/issues/23"
