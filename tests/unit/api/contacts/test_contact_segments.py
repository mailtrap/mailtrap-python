import json
from typing import Any
from urllib.parse import parse_qs
from urllib.parse import urlparse

import pytest
import responses

from mailtrap.api.resources.contact_segments import ContactSegmentsApi
from mailtrap.config import GENERAL_HOST
from mailtrap.exceptions import APIError
from mailtrap.http import HttpClient
from mailtrap.models.common import DeletedObject
from mailtrap.models.contacts import ContactSegment
from mailtrap.models.contacts import ContactSegmentCondition
from mailtrap.models.contacts import ContactSegmentListParams
from mailtrap.models.contacts import ContactSegmentListResponse
from mailtrap.models.contacts import ContactSegmentStats
from mailtrap.models.contacts import ContactSegmentWithStats
from mailtrap.models.contacts import CreateContactSegmentParams
from mailtrap.models.contacts import UpdateContactSegmentParams
from tests import conftest

ACCOUNT_ID = "321"
SEGMENT_ID = 12
BASE_CONTACT_SEGMENTS_URL = (
    f"https://{GENERAL_HOST}/api/accounts/{ACCOUNT_ID}/contacts/segments"
)
SEGMENT_INVALID_RESPONSE = {
    "errors": {
        "name": ["has already been taken"],
        "conditions": ["group 1, condition 2: operator is not allowed for this field"],
    }
}
SEGMENT_INVALID_MESSAGE = (
    "name: has already been taken; "
    "conditions: group 1, condition 2: operator is not allowed for this field"
)
CAMPAIGN_RUNNING_MESSAGE = (
    "There must be no ongoing email campaigns using this contact segment."
)


@pytest.fixture
def contact_segments_api() -> ContactSegmentsApi:
    return ContactSegmentsApi(account_id=ACCOUNT_ID, client=HttpClient(GENERAL_HOST))


@pytest.fixture
def conditions_json() -> list[list[dict[str, Any]]]:
    return [
        [
            {"name": "fields.company", "operator": "ci_contain", "value": "acme"},
            {"name": "email", "operator": "ends_with", "value": "@acme.com"},
        ],
        [
            {
                "name": "contact_events",
                "operator": "nested_contain",
                "value": [
                    {"name": "event_type", "operator": "equal", "value": "open"},
                    {"name": "campaign_id", "operator": "optional_equal", "value": None},
                    {"name": "created_at", "operator": "within_last_day", "value": 30},
                ],
            }
        ],
    ]


@pytest.fixture
def sample_segment_dict(conditions_json: list) -> dict[str, Any]:
    return {
        "id": SEGMENT_ID,
        "name": "Engaged Acme customers",
        "conditions": conditions_json,
        "created_at": "2026-11-20T10:15:30.123Z",
        "updated_at": "2026-11-21T08:02:11.456Z",
    }


@pytest.fixture
def create_segment_params() -> CreateContactSegmentParams:
    return CreateContactSegmentParams(
        name="Engaged Acme customers",
        conditions=[
            [
                ContactSegmentCondition(
                    name="fields.company", operator="ci_contain", value="acme"
                ),
                ContactSegmentCondition(
                    name="email", operator="ends_with", value="@acme.com"
                ),
            ],
            [
                ContactSegmentCondition(
                    name="contact_events",
                    operator="nested_contain",
                    value=[
                        ContactSegmentCondition(
                            name="event_type", operator="equal", value="open"
                        ),
                        ContactSegmentCondition(
                            name="campaign_id", operator="optional_equal"
                        ),
                        ContactSegmentCondition(
                            name="created_at", operator="within_last_day", value=30
                        ),
                    ],
                )
            ],
        ],
    )


class TestContactSegmentsApi:

    @pytest.mark.parametrize(
        "status_code,response_json,expected_error_message",
        [
            (
                conftest.UNAUTHORIZED_STATUS_CODE,
                conftest.UNAUTHORIZED_RESPONSE,
                conftest.UNAUTHORIZED_ERROR_MESSAGE,
            ),
            (
                conftest.FORBIDDEN_STATUS_CODE,
                conftest.FORBIDDEN_RESPONSE,
                conftest.FORBIDDEN_ERROR_MESSAGE,
            ),
            (
                conftest.RATE_LIMIT_ERROR_STATUS_CODE,
                conftest.RATE_LIMIT_ERROR_RESPONSE,
                conftest.RATE_LIMIT_ERROR_MESSAGE,
            ),
            (
                conftest.INTERNAL_SERVER_ERROR_STATUS_CODE,
                conftest.INTERNAL_SERVER_ERROR_RESPONSE,
                conftest.INTERNAL_SERVER_ERROR_MESSAGE,
            ),
            (
                conftest.VALIDATION_ERRORS_STATUS_CODE,
                {"errors": "token is out of range"},
                "token is out of range",
            ),
        ],
    )
    @responses.activate
    def test_get_contact_segments_should_raise_api_errors(
        self,
        contact_segments_api: ContactSegmentsApi,
        status_code: int,
        response_json: dict,
        expected_error_message: str,
    ) -> None:
        responses.get(
            BASE_CONTACT_SEGMENTS_URL,
            status=status_code,
            json=response_json,
        )

        with pytest.raises(APIError) as exc_info:
            contact_segments_api.get_list()

        assert exc_info.value.status == status_code
        assert expected_error_message in str(exc_info.value)

    @responses.activate
    def test_get_contact_segments_should_return_segments_and_pagination(
        self,
        contact_segments_api: ContactSegmentsApi,
        sample_segment_dict: dict,
        conditions_json: list,
    ) -> None:
        segment_without_conditions = {
            **sample_segment_dict,
            "id": 13,
            "name": "Spring sale audience",
            "conditions": [],
        }
        responses.get(
            BASE_CONTACT_SEGMENTS_URL,
            json={
                "data": [sample_segment_dict, segment_without_conditions],
                "pagination": {
                    "token": 1,
                    "prev_token": None,
                    "next_token": 2,
                    "first_url": f"{BASE_CONTACT_SEGMENTS_URL}?per_page=2&token=1",
                    "prev_url": None,
                    "current_url": f"{BASE_CONTACT_SEGMENTS_URL}?per_page=2&token=1",
                    "next_url": f"{BASE_CONTACT_SEGMENTS_URL}?per_page=2&token=2",
                },
            },
            status=200,
        )

        result = contact_segments_api.get_list()

        assert isinstance(result, ContactSegmentListResponse)
        assert all(isinstance(segment, ContactSegment) for segment in result.data)
        segment = result.data[0]
        assert segment.id == SEGMENT_ID
        assert segment.name == "Engaged Acme customers"
        assert segment.created_at == "2026-11-20T10:15:30.123Z"
        assert segment.updated_at == "2026-11-21T08:02:11.456Z"
        assert segment.conditions[0][0] == ContactSegmentCondition(
            name="fields.company", operator="ci_contain", value="acme"
        )
        # The inner conditions of a campaign event stay plain JSON.
        assert segment.conditions[1][0].value == conditions_json[1][0]["value"]
        assert result.data[1].conditions == []
        assert result.pagination is not None
        assert result.pagination.token == 1
        assert result.pagination.next_token == 2

    @responses.activate
    def test_get_contact_segments_should_return_empty_list(
        self, contact_segments_api: ContactSegmentsApi
    ) -> None:
        responses.get(
            BASE_CONTACT_SEGMENTS_URL,
            json={"data": [], "pagination": {"token": 1}},
            status=200,
        )

        result = contact_segments_api.get_list()

        assert result.data == []

    @responses.activate
    def test_get_contact_segments_should_send_per_page_and_token_query_params(
        self, contact_segments_api: ContactSegmentsApi
    ) -> None:
        responses.get(
            BASE_CONTACT_SEGMENTS_URL, json={"data": [], "pagination": {}}, status=200
        )

        contact_segments_api.get_list(ContactSegmentListParams(per_page=20, token=2))

        query = parse_qs(urlparse(responses.calls[0].request.url).query)
        assert query == {"per_page": ["20"], "token": ["2"]}

    @responses.activate
    def test_get_contact_segments_should_send_no_query_params_by_default(
        self, contact_segments_api: ContactSegmentsApi
    ) -> None:
        responses.get(
            BASE_CONTACT_SEGMENTS_URL, json={"data": [], "pagination": {}}, status=200
        )

        contact_segments_api.get_list()

        assert urlparse(responses.calls[0].request.url).query == ""

    @pytest.mark.parametrize(
        "status_code,response_json,expected_error_message",
        [
            (
                conftest.UNAUTHORIZED_STATUS_CODE,
                conftest.UNAUTHORIZED_RESPONSE,
                conftest.UNAUTHORIZED_ERROR_MESSAGE,
            ),
            (
                conftest.FORBIDDEN_STATUS_CODE,
                conftest.FORBIDDEN_RESPONSE,
                conftest.FORBIDDEN_ERROR_MESSAGE,
            ),
            (
                conftest.NOT_FOUND_STATUS_CODE,
                conftest.NOT_FOUND_RESPONSE,
                conftest.NOT_FOUND_ERROR_MESSAGE,
            ),
            (
                conftest.RATE_LIMIT_ERROR_STATUS_CODE,
                conftest.RATE_LIMIT_ERROR_RESPONSE,
                conftest.RATE_LIMIT_ERROR_MESSAGE,
            ),
            (
                conftest.INTERNAL_SERVER_ERROR_STATUS_CODE,
                conftest.INTERNAL_SERVER_ERROR_RESPONSE,
                conftest.INTERNAL_SERVER_ERROR_MESSAGE,
            ),
        ],
    )
    @responses.activate
    def test_get_contact_segment_should_raise_api_errors(
        self,
        contact_segments_api: ContactSegmentsApi,
        status_code: int,
        response_json: dict,
        expected_error_message: str,
    ) -> None:
        responses.get(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            status=status_code,
            json=response_json,
        )

        with pytest.raises(APIError) as exc_info:
            contact_segments_api.get_by_id(SEGMENT_ID)

        assert exc_info.value.status == status_code
        assert expected_error_message in str(exc_info.value)

    @responses.activate
    def test_get_contact_segment_should_return_segment_with_stats(
        self, contact_segments_api: ContactSegmentsApi, sample_segment_dict: dict
    ) -> None:
        responses.get(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            json={
                "data": {
                    **sample_segment_dict,
                    "stats": {"contacts_count": 340, "subscribed_contacts_count": 310},
                }
            },
            status=200,
        )

        segment = contact_segments_api.get_by_id(SEGMENT_ID)

        assert isinstance(segment, ContactSegmentWithStats)
        assert segment.id == SEGMENT_ID
        assert segment.name == "Engaged Acme customers"
        assert len(segment.conditions) == 2
        assert segment.stats == ContactSegmentStats(
            contacts_count=340, subscribed_contacts_count=310
        )

    @pytest.mark.parametrize(
        "status_code,response_json,expected_error_message",
        [
            (
                conftest.UNAUTHORIZED_STATUS_CODE,
                conftest.UNAUTHORIZED_RESPONSE,
                conftest.UNAUTHORIZED_ERROR_MESSAGE,
            ),
            (
                conftest.FORBIDDEN_STATUS_CODE,
                conftest.FORBIDDEN_RESPONSE,
                conftest.FORBIDDEN_ERROR_MESSAGE,
            ),
            (
                conftest.RATE_LIMIT_ERROR_STATUS_CODE,
                conftest.RATE_LIMIT_ERROR_RESPONSE,
                conftest.RATE_LIMIT_ERROR_MESSAGE,
            ),
            (
                conftest.INTERNAL_SERVER_ERROR_STATUS_CODE,
                conftest.INTERNAL_SERVER_ERROR_RESPONSE,
                conftest.INTERNAL_SERVER_ERROR_MESSAGE,
            ),
            (
                conftest.VALIDATION_ERRORS_STATUS_CODE,
                SEGMENT_INVALID_RESPONSE,
                SEGMENT_INVALID_MESSAGE,
            ),
        ],
    )
    @responses.activate
    def test_create_contact_segment_should_raise_api_errors(
        self,
        contact_segments_api: ContactSegmentsApi,
        create_segment_params: CreateContactSegmentParams,
        status_code: int,
        response_json: dict,
        expected_error_message: str,
    ) -> None:
        responses.post(
            BASE_CONTACT_SEGMENTS_URL,
            status=status_code,
            json=response_json,
        )

        with pytest.raises(APIError) as exc_info:
            contact_segments_api.create(create_segment_params)

        assert exc_info.value.status == status_code
        assert expected_error_message in str(exc_info.value)

    @responses.activate
    def test_create_contact_segment_should_return_created_segment(
        self,
        contact_segments_api: ContactSegmentsApi,
        create_segment_params: CreateContactSegmentParams,
        sample_segment_dict: dict,
    ) -> None:
        responses.post(
            BASE_CONTACT_SEGMENTS_URL,
            json={"data": sample_segment_dict},
            status=201,
        )

        segment = contact_segments_api.create(create_segment_params)

        assert isinstance(segment, ContactSegment)
        assert segment == ContactSegment(**sample_segment_dict)

    @responses.activate
    def test_create_contact_segment_should_send_flat_body_with_conditions(
        self,
        contact_segments_api: ContactSegmentsApi,
        create_segment_params: CreateContactSegmentParams,
        sample_segment_dict: dict,
        conditions_json: list,
    ) -> None:
        responses.post(
            BASE_CONTACT_SEGMENTS_URL,
            json={"data": sample_segment_dict},
            status=201,
        )

        contact_segments_api.create(create_segment_params)

        # The campaign_id condition's None value is left out; the API reads
        # that as null.
        assert json.loads(responses.calls[0].request.body) == {
            "name": "Engaged Acme customers",
            "conditions": [
                conditions_json[0],
                [
                    {
                        "name": "contact_events",
                        "operator": "nested_contain",
                        "value": [
                            {"name": "event_type", "operator": "equal", "value": "open"},
                            {"name": "campaign_id", "operator": "optional_equal"},
                            {
                                "name": "created_at",
                                "operator": "within_last_day",
                                "value": 30,
                            },
                        ],
                    }
                ],
            ],
        }

    @responses.activate
    def test_create_contact_segment_without_conditions_should_leave_them_out(
        self, contact_segments_api: ContactSegmentsApi, sample_segment_dict: dict
    ) -> None:
        responses.post(
            BASE_CONTACT_SEGMENTS_URL,
            json={"data": {**sample_segment_dict, "conditions": []}},
            status=201,
        )

        segment = contact_segments_api.create(
            CreateContactSegmentParams(name="Engaged Acme customers")
        )

        assert json.loads(responses.calls[0].request.body) == {
            "name": "Engaged Acme customers"
        }
        assert segment.conditions == []

    @pytest.mark.parametrize(
        "status_code,response_json,expected_error_message",
        [
            (
                conftest.UNAUTHORIZED_STATUS_CODE,
                conftest.UNAUTHORIZED_RESPONSE,
                conftest.UNAUTHORIZED_ERROR_MESSAGE,
            ),
            (
                conftest.FORBIDDEN_STATUS_CODE,
                conftest.FORBIDDEN_RESPONSE,
                conftest.FORBIDDEN_ERROR_MESSAGE,
            ),
            (
                conftest.NOT_FOUND_STATUS_CODE,
                conftest.NOT_FOUND_RESPONSE,
                conftest.NOT_FOUND_ERROR_MESSAGE,
            ),
            (
                conftest.RATE_LIMIT_ERROR_STATUS_CODE,
                conftest.RATE_LIMIT_ERROR_RESPONSE,
                conftest.RATE_LIMIT_ERROR_MESSAGE,
            ),
            (
                conftest.INTERNAL_SERVER_ERROR_STATUS_CODE,
                conftest.INTERNAL_SERVER_ERROR_RESPONSE,
                conftest.INTERNAL_SERVER_ERROR_MESSAGE,
            ),
            (
                conftest.VALIDATION_ERRORS_STATUS_CODE,
                SEGMENT_INVALID_RESPONSE,
                SEGMENT_INVALID_MESSAGE,
            ),
        ],
    )
    @responses.activate
    def test_update_contact_segment_should_raise_api_errors(
        self,
        contact_segments_api: ContactSegmentsApi,
        status_code: int,
        response_json: dict,
        expected_error_message: str,
    ) -> None:
        responses.patch(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            status=status_code,
            json=response_json,
        )

        with pytest.raises(APIError) as exc_info:
            contact_segments_api.update(
                SEGMENT_ID, UpdateContactSegmentParams(name="Acme customers")
            )

        assert exc_info.value.status == status_code
        assert expected_error_message in str(exc_info.value)

    @responses.activate
    def test_update_contact_segment_with_only_name_should_leave_conditions_out(
        self, contact_segments_api: ContactSegmentsApi, sample_segment_dict: dict
    ) -> None:
        responses.patch(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            json={"data": {**sample_segment_dict, "name": "Acme customers"}},
            status=200,
        )

        segment = contact_segments_api.update(
            SEGMENT_ID, UpdateContactSegmentParams(name="Acme customers")
        )

        assert json.loads(responses.calls[0].request.body) == {"name": "Acme customers"}
        assert isinstance(segment, ContactSegment)
        assert segment.name == "Acme customers"
        assert len(segment.conditions) == 2

    @responses.activate
    def test_update_contact_segment_with_empty_conditions_should_send_them(
        self, contact_segments_api: ContactSegmentsApi, sample_segment_dict: dict
    ) -> None:
        responses.patch(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            json={"data": {**sample_segment_dict, "conditions": []}},
            status=200,
        )

        segment = contact_segments_api.update(
            SEGMENT_ID, UpdateContactSegmentParams(conditions=[])
        )

        assert json.loads(responses.calls[0].request.body) == {"conditions": []}
        assert segment.conditions == []

    @responses.activate
    def test_update_contact_segment_should_send_replaced_conditions(
        self, contact_segments_api: ContactSegmentsApi, sample_segment_dict: dict
    ) -> None:
        conditions = [[{"name": "list_ids", "operator": "equal", "value": [3229]}]]
        responses.patch(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            json={"data": {**sample_segment_dict, "conditions": conditions}},
            status=200,
        )

        segment = contact_segments_api.update(
            SEGMENT_ID,
            UpdateContactSegmentParams(
                conditions=[
                    [
                        ContactSegmentCondition(
                            name="list_ids", operator="equal", value=[3229]
                        )
                    ]
                ]
            ),
        )

        assert json.loads(responses.calls[0].request.body) == {"conditions": conditions}
        assert segment.conditions[0][0].value == [3229]

    @pytest.mark.parametrize(
        "status_code,response_json,expected_error_message",
        [
            (
                conftest.UNAUTHORIZED_STATUS_CODE,
                conftest.UNAUTHORIZED_RESPONSE,
                conftest.UNAUTHORIZED_ERROR_MESSAGE,
            ),
            (
                conftest.FORBIDDEN_STATUS_CODE,
                conftest.FORBIDDEN_RESPONSE,
                conftest.FORBIDDEN_ERROR_MESSAGE,
            ),
            (
                conftest.NOT_FOUND_STATUS_CODE,
                conftest.NOT_FOUND_RESPONSE,
                conftest.NOT_FOUND_ERROR_MESSAGE,
            ),
            (
                conftest.RATE_LIMIT_ERROR_STATUS_CODE,
                conftest.RATE_LIMIT_ERROR_RESPONSE,
                conftest.RATE_LIMIT_ERROR_MESSAGE,
            ),
            (
                conftest.INTERNAL_SERVER_ERROR_STATUS_CODE,
                conftest.INTERNAL_SERVER_ERROR_RESPONSE,
                conftest.INTERNAL_SERVER_ERROR_MESSAGE,
            ),
            (
                conftest.VALIDATION_ERRORS_STATUS_CODE,
                {"errors": {"base": [CAMPAIGN_RUNNING_MESSAGE]}},
                f"base: {CAMPAIGN_RUNNING_MESSAGE}",
            ),
        ],
    )
    @responses.activate
    def test_delete_contact_segment_should_raise_api_errors(
        self,
        contact_segments_api: ContactSegmentsApi,
        status_code: int,
        response_json: dict,
        expected_error_message: str,
    ) -> None:
        responses.delete(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            status=status_code,
            json=response_json,
        )

        with pytest.raises(APIError) as exc_info:
            contact_segments_api.delete(SEGMENT_ID)

        assert exc_info.value.status == status_code
        assert expected_error_message in str(exc_info.value)

    @responses.activate
    def test_delete_contact_segment_should_return_deleted_object(
        self, contact_segments_api: ContactSegmentsApi
    ) -> None:
        responses.delete(
            f"{BASE_CONTACT_SEGMENTS_URL}/{SEGMENT_ID}",
            status=204,
        )

        deleted_object = contact_segments_api.delete(SEGMENT_ID)

        assert isinstance(deleted_object, DeletedObject)
        assert deleted_object.id == SEGMENT_ID
