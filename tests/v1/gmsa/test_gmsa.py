from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {
    'Authorization': 'Bearer ihatetomergol'
}

# Add here to check that the gmsa has the right principal names and was created in the right place -  TWO TESTS
# Add here Update Test

def test_valid_create_gmsa(client, valid_create_gmsa_request):
    response = client.request(
        url="/api/v1/gmsa/createGMSA",
        method="POST",
        json=jsonable_encoder(valid_create_gmsa_request),
        headers=headers
    )
    print("before response")
    print(response)

    assert response.status_code == 200


def test_invalid_create_gmsa(client, invalid_create_gmsa_request):
    response = client.request(
        url="/api/v1/gmsa/createGMSA",
        method="POST",
        json=jsonable_encoder(invalid_create_gmsa_request),
        headers=headers
    )
    
    print(response)

    assert response.status_code == 422


def test_valid_remove_gmsa(client, valid_remove_gmsa_request):
    response = client.request(
        url="/api/v1/gmsa/deleteGMSA",
        method="DELETE",
        json=jsonable_encoder(valid_remove_gmsa_request), 
        headers=headers
    )
    print(response)

    assert response.status_code == 200

def test_invalid_remove_gmsa(client, invalid_remove_gmsa_request):
    response = client.request(
        url="/api/v1/gmsa/deleteGMSA",
        method="DELETE",
        json=jsonable_encoder(invalid_remove_gmsa_request),
        headers=headers
    )
   
    print(response)

    assert response.status_code == 422