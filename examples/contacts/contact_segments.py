import os
from typing import Optional

import mailtrap as mt
from mailtrap.models.common import DeletedObject
from mailtrap.models.contacts import ContactSegment
from mailtrap.models.contacts import ContactSegmentListResponse
from mailtrap.models.contacts import ContactSegmentWithStats

API_KEY = os.environ["MAILTRAP_API_KEY"]
ACCOUNT_ID = os.environ["MAILTRAP_ACCOUNT_ID"]

client = mt.MailtrapClient(token=API_KEY, account_id=ACCOUNT_ID)
contact_segments_api = client.contacts_api.contact_segments


def list_contact_segments(token: Optional[int] = None) -> ContactSegmentListResponse:
    # `token` is the page number (page-token pagination); `per_page` caps at
    # 100 (default 50). Segments come without contact counts.
    return contact_segments_api.get_list(
        mt.ContactSegmentListParams(per_page=50, token=token)
    )


def create_contact_segment(
    name: str, conditions: Optional[list[list[mt.ContactSegmentCondition]]] = None
) -> ContactSegment:
    # A contact matches when it matches every condition of at least one group.
    # The API docs list the names, operators and values; an invalid condition
    # gets a 422 that says what is wrong.
    params = mt.CreateContactSegmentParams(name=name, conditions=conditions)
    return contact_segments_api.create(params)


def get_contact_segment(segment_id: int) -> ContactSegmentWithStats:
    # The contact counts are in `stats`.
    return contact_segments_api.get_by_id(segment_id)


def update_contact_segment(
    segment_id: int,
    name: Optional[str] = None,
    conditions: Optional[list[list[mt.ContactSegmentCondition]]] = None,
) -> ContactSegment:
    # Fields left out are not sent and stay as they are; `conditions=[]`
    # removes all conditions.
    params = mt.UpdateContactSegmentParams(name=name, conditions=conditions)
    return contact_segments_api.update(segment_id, params)


def delete_contact_segment(segment_id: int) -> DeletedObject:
    return contact_segments_api.delete(segment_id)


if __name__ == "__main__":
    segments = list_contact_segments()
    print(segments)

    created = create_contact_segment(
        name="Example customers",
        conditions=[
            [
                mt.ContactSegmentCondition(
                    name="email", operator="ends_with", value="@example.com"
                )
            ]
        ],
    )
    print(created)

    segment = get_contact_segment(created.id)
    print(segment.stats)

    renamed = update_contact_segment(created.id, name="Example customers (renamed)")
    print(renamed)

    cleared = update_contact_segment(created.id, conditions=[])
    print(cleared)

    deleted = delete_contact_segment(created.id)
    print(deleted)
