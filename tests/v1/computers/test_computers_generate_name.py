from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}


def test_valid_computer_name_generator_request(
    client, valid_computer_name_generator_request
):
    response = client.post(
        "/api/v1/computers/generate-name",
        json=jsonable_encoder(valid_computer_name_generator_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_computer_name_generator_request(
    client, invalid_computer_name_generator_request
):
    response = client.post(
        "/api/v1/computers/generate-name",
        json=jsonable_encoder(invalid_computer_name_generator_request),
        headers=headers,
    )
    print(response)
    assert response.status_code == 422


def test_too_long_computer_name_generator_request(
    client, too_long_computer_name_generator_request
):
    response = client.post(
        "/api/v1/computers/generate-name",
        json=jsonable_encoder(too_long_computer_name_generator_request),
        headers=headers,
    )
    assert response.status_code == 422
