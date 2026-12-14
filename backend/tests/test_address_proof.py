
from app.core.token import create_access_token



def get_auth_headers(user_id, role="rider"):
    token = create_access_token({
        "sub": str(user_id),
        "role": role
    })

    return {
        "Authorization": f"Bearer {token}"
    }


def create_test_user(client, admin_headers, role):
    response = client.post(
        "/users/",
        json={
            "name": f"Test {role.title()}",
            "email": f"test_{role}@example.com",
            "phone": "9876543210" if role == "rider" else "9876543211",
            "role": role,
            "age": 25
        },
        headers=admin_headers
    )

    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_admin_can_reject_without_document(client, admin_headers):
    user_id = create_test_user(client, admin_headers, "rider")

    response = client.put(
        f"/users/admin/users/{user_id}/address-proof/review",
        json={
            "status": "rejected",
            "rejection_reason": "Address proof is unclear"
        },
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["address_proof_status"] == "rejected"
    assert response.json()["rejection_reason"] == "Address proof is unclear"


def test_rejection_without_reason_returns_422(client, admin_headers):
    user_id = create_test_user(client, admin_headers, "rider")

    response = client.put(
        f"/users/admin/users/{user_id}/address-proof/review",
        json={"status": "rejected"},
        headers=admin_headers
    )

    assert response.status_code == 422


def test_verification_without_document_returns_400(client, admin_headers):
    user_id = create_test_user(client, admin_headers, "rider")

    response = client.put(
        f"/users/admin/users/{user_id}/address-proof/review",
        json={"status": "verified"},
        headers=admin_headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Cannot verify without an uploaded address proof"
    )


def test_admin_can_verify_with_document(client, admin_headers):
    driver_id = create_test_user(client, admin_headers, "driver")

    driver_headers = get_auth_headers(driver_id, "driver")

    upload_response = client.post(
        "/users/me/address-proof",
        headers=driver_headers,
        files={
            "file": (
                "test_document.pdf",
                b"%PDF-1.4\nTest address proof document",
                "application/pdf"
            )
        }
    )

    assert upload_response.status_code == 200, upload_response.text

    response = client.put(
        f"/users/admin/users/{driver_id}/address-proof/review",
        json={"status": "verified"},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["address_proof_status"] == "verified"
    assert response.json()["rejection_reason"] is None

def test_non_admin_cannot_review_address_proof(client, admin_headers):
    user_id = create_test_user(client, admin_headers, "rider")

    rider_headers = get_auth_headers(user_id, "rider")

    response = client.put(
        f"/users/admin/users/{user_id}/address-proof/review",
        json={
            "status": "rejected",
            "rejection_reason": "Invalid document"
        },
        headers=rider_headers
    )

    assert response.status_code == 403


def test_admin_can_review_driver_address_proof(client, admin_headers):
    driver_id = create_test_user(client, admin_headers,"driver")

    response = client.put(
        f"/users/admin/drivers/{driver_id}/address-proof/review",
        json={
            "status": "rejected",
            "rejection_reason": "Document details do not match"
        },
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "driver"
    assert response.json()["address_proof_status"] == "rejected"
