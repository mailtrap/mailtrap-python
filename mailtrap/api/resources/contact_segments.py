from typing import Optional

from mailtrap.http import HttpClient
from mailtrap.models.common import DeletedObject
from mailtrap.models.contacts import ContactSegment
from mailtrap.models.contacts import ContactSegmentListParams
from mailtrap.models.contacts import ContactSegmentListResponse
from mailtrap.models.contacts import ContactSegmentResponse
from mailtrap.models.contacts import ContactSegmentWithStats
from mailtrap.models.contacts import ContactSegmentWithStatsResponse
from mailtrap.models.contacts import CreateContactSegmentParams
from mailtrap.models.contacts import UpdateContactSegmentParams


class ContactSegmentsApi:
    def __init__(self, client: HttpClient, account_id: str) -> None:
        self._account_id = account_id
        self._client = client

    def get_list(
        self, params: Optional[ContactSegmentListParams] = None
    ) -> ContactSegmentListResponse:
        """
        List the account's contact segments, oldest first, one page at a time.
        Segments come without contact counts; ``get_by_id`` has them. Pass
        ``pagination.next_token`` with the same ``per_page`` to get the next
        page. Omit ``params`` for the first page with API defaults.
        """
        query_params = params.api_query_params if params else None
        response = self._client.get(self._api_path(), params=query_params or None)
        return ContactSegmentListResponse(**response)

    def get_by_id(self, segment_id: int) -> ContactSegmentWithStats:
        """Get a contact segment by ID, with its contact counts in ``stats``."""
        response = self._client.get(self._api_path(segment_id))
        return ContactSegmentWithStatsResponse(**response).data

    def create(self, segment_params: CreateContactSegmentParams) -> ContactSegment:
        """
        Create a contact segment. Invalid conditions are refused with ``422``
        and nothing is saved.
        """
        response = self._client.post(self._api_path(), json=segment_params.api_data)
        return ContactSegmentResponse(**response).data

    def update(
        self, segment_id: int, segment_params: UpdateContactSegmentParams
    ) -> ContactSegment:
        """
        Update a contact segment's name, conditions or both. Only the fields
        given in ``segment_params`` are sent.
        """
        response = self._client.patch(
            self._api_path(segment_id),
            json=segment_params.api_data,
        )
        return ContactSegmentResponse(**response).data

    def delete(self, segment_id: int) -> DeletedObject:
        """
        Delete a contact segment and remove it from the audience of draft
        campaigns. A segment can't be deleted while a campaign that uses it is
        scheduled, under review, queued or sending.
        """
        self._client.delete(self._api_path(segment_id))
        return DeletedObject(segment_id)

    def _api_path(self, segment_id: Optional[int] = None) -> str:
        path = f"/api/accounts/{self._account_id}/contacts/segments"
        if segment_id is not None:
            return f"{path}/{segment_id}"
        return path
