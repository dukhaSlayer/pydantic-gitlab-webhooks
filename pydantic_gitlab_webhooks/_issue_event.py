from typing import Literal, Optional

from pydantic import BaseModel

from ._common import Issue as BaseIssue
from ._common import Label, User
from ._types import Change


class Issue(BaseIssue):
    # absent on payloads from the webhook admin "Test" button, which builds
    # hook data without the service layer's action merge
    action: Optional[
        Literal["open"] | Literal["close"] | Literal["reopen"] | Literal["update"]
    ] = None


class Changes(BaseModel):
    title: Optional[Change[Optional[str]]] = None
    assignee_ids: Optional[Change[Optional[list[int]]]] = None
    # On action=update, added/removed assignees also arrive as previous/current
    # arrays of full user hook attrs.
    assignees: Optional[Change[list[User]]] = None
    assignee_id: Optional[Change[Optional[int]]] = None
    description: Optional[Change[Optional[str]]] = None
    milestone_id: Optional[Change[Optional[int]]] = None
    state: Optional[Change[str]] = None
    labels: Optional[Change[Optional[list[Label]]]] = None
