import pytest

URL = "/api/v1/restaurants/"


@pytest.mark.parametrize(
    "params, expected",
    [
        ({}, 200),
        ({"skip": 0, "limit": 100}, 200),
        ({"skip": -1}, 422),
        ({"limit": 0}, 422),
        ({"limit": 101}, 422),
    ],
)
def test_pagination_limits(client, table, params, expected):
    assert client.get(URL, params=params).status_code == expected
