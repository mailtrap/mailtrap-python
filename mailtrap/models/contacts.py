from datetime import datetime
from typing import Any
from typing import Optional
from typing import Union
from typing import cast

from pydantic import Field
from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from mailtrap.models.common import Pagination
from mailtrap.models.common import RequestParams


@dataclass
class CreateContactFieldParams(RequestParams):
    name: str
    data_type: str
    merge_tag: str


@dataclass
class UpdateContactFieldParams(RequestParams):
    name: Optional[str] = None
    merge_tag: Optional[str] = None

    def __post_init__(self) -> None:
        if all(value is None for value in [self.name, self.merge_tag]):
            raise ValueError("At least one field must be provided for update action")


@dataclass
class ContactField:
    id: int
    name: str
    data_type: str
    merge_tag: str


@dataclass
class ContactListParams(RequestParams):
    name: str


@dataclass
class ContactListsFilterParams(RequestParams):
    # Filter contact lists by name (case-insensitive prefix match).
    search: Optional[str] = None


@dataclass
class ContactList:
    id: int
    name: str


@dataclass
class ContactSubscriptionTopic:
    """
    A contact's status for one subscription topic on one sending domain.
    ``status`` is ``"subscribed"`` or ``"unsubscribed"``; ``domain_id`` is the
    sending domain's ID, as in the Domains API, or ``None`` when the API leaves
    it out.
    """

    subscription_topic_id: int
    status: str
    domain_id: Optional[int] = None


@dataclass
class CreateContactParams(RequestParams):
    email: str
    fields: Optional[dict[str, Union[str, int, float, bool]]] = (
        None  # field_merge_tag: value
    )
    list_ids: Optional[list[int]] = None
    # Topic and domain pairs left out keep their status.
    subscription_topics: Optional[list[ContactSubscriptionTopic]] = None


@dataclass
class UpdateContactParams(RequestParams):
    email: Optional[str] = None
    fields: Optional[dict[str, Union[str, int, float, bool]]] = (
        None  # field_merge_tag: value
    )
    list_ids_included: Optional[list[int]] = None
    list_ids_excluded: Optional[list[int]] = None
    unsubscribed: Optional[bool] = None
    # Topic and domain pairs left out keep their status.
    subscription_topics: Optional[list[ContactSubscriptionTopic]] = None

    def __post_init__(self) -> None:
        if all(
            value is None
            for value in [
                self.email,
                self.fields,
                self.list_ids_included,
                self.list_ids_excluded,
                self.unsubscribed,
                self.subscription_topics,
            ]
        ):
            raise ValueError("At least one field must be provided for update action")


@dataclass
class Contact:
    """
    ``subscription_topics`` has the contact's status for every topic on every
    sending domain. It is ``None`` both when the account has no subscription
    topics and when the preferences couldn't be read (retry the request).
    """

    id: str
    email: str
    fields: dict[str, Union[str, int, float, bool]]  # field_merge_tag: value
    list_ids: list[int]
    status: str
    created_at: int
    updated_at: int
    subscription_topics: Optional[list[ContactSubscriptionTopic]] = None


@dataclass
class ContactResponse:
    data: Contact


@dataclass
class ContactsPagination:
    """
    Cursor pagination metadata returned with the contacts list. Tokens are
    opaque strings, not page numbers. ``next_token`` is ``None`` on the last
    page; ``prev_token`` and ``prev_url`` are always ``None``.
    """

    token: Optional[str] = None
    prev_token: Optional[str] = None
    next_token: Optional[str] = None
    first_url: Optional[str] = None
    prev_url: Optional[str] = None
    current_url: Optional[str] = None
    next_url: Optional[str] = None


@dataclass
class ContactsListResponse:
    """Paginated response from listing contacts."""

    data: list[Contact] = Field(default_factory=list)
    pagination: Optional[ContactsPagination] = None


@dataclass
class ContactsListParams(RequestParams):
    """
    Query params for listing contacts. Filters left out are not sent, and a
    contact must match all filters given. ``status`` is ``"subscribed"`` or
    ``"unsubscribed"``; ``email`` matches any part of the address, ignoring
    case. ``token`` is the ``next_token`` of the previous page; ``per_page``
    is capped at 50 (default 25).
    """

    list_id: Optional[int] = None
    segment_id: Optional[int] = None
    status: Optional[str] = None
    email: Optional[str] = None
    per_page: Optional[int] = None
    token: Optional[str] = None


@dataclass
class ContactImport:
    id: int
    status: str
    created_contacts_count: Optional[int] = None
    updated_contacts_count: Optional[int] = None
    contacts_over_limit_count: Optional[int] = None


@dataclass
class ImportContactParams(RequestParams):
    email: str
    fields: Optional[dict[str, Union[str, int, float, bool]]] = (
        None  # field_merge_tag: value
    )
    list_ids_included: Optional[list[int]] = None
    list_ids_excluded: Optional[list[int]] = None
    subscription_topics: Optional[list[ContactSubscriptionTopic]] = None


@dataclass
class ContactExportFilter(RequestParams):
    name: str
    operator: str
    value: list[int]


@dataclass
class CreateContactExportParams(RequestParams):
    filters: list[ContactExportFilter]


@dataclass
class ContactExportDetail:
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    url: Optional[str] = None


@dataclass
class ContactEventParams(RequestParams):
    name: str
    params: Optional[dict[str, Any]] = None


@dataclass
class ContactEvent:
    contact_id: str
    contact_email: str
    name: str
    params: Optional[dict[str, Any]] = None


@dataclass
class ContactSegmentCondition:
    """
    One condition of a contact segment. ``value`` is any JSON value the
    operator takes, or ``None`` for an operator that takes none. See the
    Contact Segments section of the API docs
    (https://docs.mailtrap.io/developers) for the names, operators and values;
    the API answers ``422`` when a condition is invalid.
    """

    name: str
    operator: str
    value: Any = None


def _conditions_api_data(
    conditions: list[list[ContactSegmentCondition]],
) -> list[list[dict[str, Any]]]:
    # Dumped without exclude_none, so a condition without a value still
    # sends "value": null.
    return cast(
        list[list[dict[str, Any]]],
        TypeAdapter(list[list[ContactSegmentCondition]]).dump_python(conditions),
    )


@dataclass
class ContactSegment:
    """
    A contact segment. ``conditions`` is a list of groups, each a list of
    conditions: a contact matches when it matches every condition of at least
    one group. ``created_at`` and ``updated_at`` are ISO 8601 timestamps.
    """

    id: int
    name: str
    conditions: list[list[ContactSegmentCondition]]
    created_at: str
    updated_at: str


@dataclass
class ContactSegmentStats:
    """
    Contact counts of a segment. ``contacts_count`` includes unsubscribed
    contacts; ``subscribed_contacts_count`` counts only the subscribed ones.
    """

    contacts_count: int
    subscribed_contacts_count: int


@dataclass
class ContactSegmentWithStats(ContactSegment):
    """A contact segment with its contact counts, as ``get_by_id`` returns it."""

    stats: ContactSegmentStats


@dataclass
class ContactSegmentResponse:
    """Envelope of a single-segment response."""

    data: ContactSegment


@dataclass
class ContactSegmentWithStatsResponse:
    """Envelope of the get-segment response."""

    data: ContactSegmentWithStats


@dataclass
class ContactSegmentListResponse:
    """Paginated response from listing contact segments."""

    data: list[ContactSegment] = Field(default_factory=list)
    pagination: Optional[Pagination] = None


@dataclass
class ContactSegmentListParams(RequestParams):
    """
    Query params for listing contact segments. ``token`` is the page number
    and ``per_page`` is capped at 100 (default 50).
    """

    per_page: Optional[int] = None
    token: Optional[int] = None


@dataclass
class CreateContactSegmentParams(RequestParams):
    """
    Attributes for creating a contact segment (sent as a flat JSON body).
    Left out, ``conditions`` is not sent and the segment has none.
    """

    name: str
    conditions: Optional[list[list[ContactSegmentCondition]]] = None

    @property
    def api_data(self) -> dict[str, Any]:
        data = dict(super().api_data)
        # Send the conditions as given: exclude_none would drop their
        # "value": null.
        if self.conditions is not None:
            data["conditions"] = _conditions_api_data(self.conditions)
        return data


@dataclass
class UpdateContactSegmentParams(RequestParams):
    """
    Attributes for updating a contact segment (sent as a flat JSON body).
    Fields left out are not sent and stay as they are. ``conditions``
    replaces all conditions, and ``[]`` removes them.
    """

    name: Optional[str] = None
    conditions: Optional[list[list[ContactSegmentCondition]]] = None

    def __post_init__(self) -> None:
        if all(value is None for value in [self.name, self.conditions]):
            raise ValueError("At least one field must be provided for update action")

    @property
    def api_data(self) -> dict[str, Any]:
        data = dict(super().api_data)
        # Send the conditions as given: exclude_none would drop their
        # "value": null.
        if self.conditions is not None:
            data["conditions"] = _conditions_api_data(self.conditions)
        return data
