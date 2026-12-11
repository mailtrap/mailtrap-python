import os
from dataclasses import replace
from typing import Optional
from typing import Union

import mailtrap as mt
from mailtrap.models.common import DeletedObject
from mailtrap.models.contacts import Contact
from mailtrap.models.contacts import ContactsListResponse

API_KEY = os.environ["MAILTRAP_API_KEY"]
ACCOUNT_ID = os.environ["MAILTRAP_ACCOUNT_ID"]
CONTACT_SEGMENT_ID = 12  # the ID of one of your contact segments

client = mt.MailtrapClient(token=API_KEY, account_id=ACCOUNT_ID)
contacts_api = client.contacts_api.contacts


def list_contacts(
    segment_id: Optional[int] = None,
    status: Optional[str] = None,
    token: Optional[str] = None,
) -> ContactsListResponse:
    # Filters left out are not sent; `list_id` and `email` (any part of the
    # address) filter too. `status` is "subscribed" or "unsubscribed".
    # `token` is the `next_token` of the previous page (cursor pagination);
    # `per_page` caps at 50 (default 25).
    return contacts_api.get_list(
        mt.ContactsListParams(
            segment_id=segment_id, status=status, per_page=25, token=token
        )
    )


def create_contact(
    email: str,
    fields: Optional[dict[str, Union[str, int, float, bool]]] = None,
    list_ids: Optional[list[int]] = None,
) -> Contact:
    params = mt.CreateContactParams(
        email=email,
        fields=fields,
        list_ids=list_ids,
    )
    return contacts_api.create(params)


def update_contact(
    contact_id_or_email: str,
    new_email: Optional[str] = None,
    fields: Optional[dict[str, Union[str, int, float, bool]]] = None,
    list_ids_included: Optional[list[int]] = None,
    list_ids_excluded: Optional[list[int]] = None,
    unsubscribed: Optional[bool] = None,
    subscription_topics: Optional[list[mt.ContactSubscriptionTopic]] = None,
) -> Contact:
    # Only the topic and domain pairs in `subscription_topics` change; the
    # contact's other topic preferences keep their status.
    params = mt.UpdateContactParams(
        email=new_email,
        fields=fields,
        list_ids_included=list_ids_included,
        list_ids_excluded=list_ids_excluded,
        unsubscribed=unsubscribed,
        subscription_topics=subscription_topics,
    )
    return contacts_api.update(contact_id_or_email, params)


def get_contact(contact_id_or_email: str) -> Contact:
    return contacts_api.get_by_id(contact_id_or_email)


def delete_contact(contact_id_or_email: str) -> DeletedObject:
    return contacts_api.delete(contact_id_or_email)


if __name__ == "__main__":
    created_contact = create_contact(
        email="testemail@test.com",
        fields={
            "first_name": "Test",
            "last_name": "Test",
        },
    )
    print(created_contact)

    updated_contact = update_contact(
        created_contact.id,
        fields={
            "first_name": "John",
            "last_name": "Doe",
        },
    )
    print(updated_contact)

    contact = get_contact(updated_contact.id)
    print(contact)

    # The contact's status for every subscription topic on every sending
    # domain; None when the account has no subscription topics.
    if contact.subscription_topics:
        preference = contact.subscription_topics[0]
        unsubscribed_contact = update_contact(
            contact.id,
            subscription_topics=[replace(preference, status="unsubscribed")],
        )
        print(unsubscribed_contact.subscription_topics)

    deleted_contact = delete_contact(updated_contact.id)
    print(deleted_contact)

    # The subscribed contacts of a segment. Pass `next_token` as `token`, with
    # the same filters, to get the next page; it is None on the last page.
    page = list_contacts(segment_id=CONTACT_SEGMENT_ID, status="subscribed")
    print([contact.email for contact in page.data])
    if page.pagination is not None and page.pagination.next_token is not None:
        next_page = list_contacts(
            segment_id=CONTACT_SEGMENT_ID,
            status="subscribed",
            token=page.pagination.next_token,
        )
        print([contact.email for contact in next_page.data])
