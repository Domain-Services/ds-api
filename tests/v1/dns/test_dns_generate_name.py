from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}


def test_valid_dns_generator_request(client, valid_dns_generator_request):
    response = client.post(
        "/api/v1/dns/generate-name",
        json=jsonable_encoder(valid_dns_generator_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_dns_generator_request(client, invalid_dns_generator_request):
    response = client.post(
        "/api/v1/dns/generate-name",
        json=jsonable_encoder(invalid_dns_generator_request),
        headers=headers,
    )
    print(response)
    assert response.status_code == 422
