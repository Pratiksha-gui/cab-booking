
import pytest
from app.database import get_db
from app.models.user import User
from app.models.ride import Ride
from app.models.payment import Payment
from app.core.token import create_access_token


@pytest.fixture
def payment_setup(client):
    db = next(client.app.dependency_overrides[get_db]())

    rider = User(
        name="Payment Rider",
        email="payment_rider@test.com",
        phone="9000000101",
        role="rider",
        is_active=True
    )

    other_rider = User(
        name="Other Rider",
        email="other_payment_rider@test.com",
        phone="9000000102",
        role="rider",
        is_active=True
    )

    admin = User(
        name="Payment Admin",
        email="payment_admin@test.com",
        role="admin",
        is_active=True
    )

    db.add_all([rider, other_rider, admin])
    db.commit()

    db.refresh(rider)
    db.refresh(other_rider)
    db.refresh(admin)

    ride = Ride(
        rider_id=rider.id,
        pickup_location="Pickup",
        drop_location="Drop",
        pickup_latitude=12.9716,
        pickup_longitude=77.5946,
        drop_latitude=12.9352,
        drop_longitude=77.6245,
        estimated_distance_km=5.0,
        estimated_fare=100.00,
        status="completed"
    )

    db.add(ride)
    db.commit()
    db.refresh(ride)

    payment = Payment(
        ride_id=ride.id,
        rider_id=rider.id,
        amount=100.00,
        currency="INR",
        status="pending",
        razorpay_order_id="order_test_123"
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    def headers(user):
        token = create_access_token({
            "sub": str(user.id),
            "role": user.role
        })
        return {"Authorization": f"Bearer {token}"}

    result = {
        "rider": headers(rider),
        "other_rider": headers(other_rider),
        "admin": headers(admin),
        "ride_id": ride.id,
        "payment_id": payment.id
    }

    db.close()
    return result


def test_rider_payment_history(client, payment_setup):
    response = client.get(
        "/payments/my-history",
        headers=payment_setup["rider"]
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "pending"


def test_other_rider_cannot_verify_payment(client, payment_setup):
    response = client.post(
        "/payments/verify",
        json={
            "razorpay_order_id": "order_test_123",
            "razorpay_payment_id": "pay_test_123",
            "razorpay_signature": "signature"
        },
        headers=payment_setup["other_rider"]
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Payment order not found"


def test_mark_payment_failed(client, payment_setup):
    response = client.post(
        "/payments/failed",
        json={"razorpay_order_id": "order_test_123"},
        headers=payment_setup["rider"]
    )

    assert response.status_code == 200
    assert response.json()["status"] == "failed"


def test_mark_failed_payment_twice(client, payment_setup):
    headers = payment_setup["rider"]

    client.post(
        "/payments/failed",
        json={"razorpay_order_id": "order_test_123"},
        headers=headers
    )

    response = client.post(
        "/payments/failed",
        json={"razorpay_order_id": "order_test_123"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert response.json()["message"] == "Payment is already marked as failed"


def test_failed_payment_not_found(client, payment_setup):
    response = client.post(
        "/payments/failed",
        json={"razorpay_order_id": "unknown_order"},
        headers=payment_setup["rider"]
    )

    assert response.status_code == 404


def test_admin_can_view_all_payments(client, payment_setup):
    response = client.get(
        "/payments/admin/all",
        headers=payment_setup["admin"]
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "pending"


def test_rider_cannot_view_admin_payments(client, payment_setup):
    response = client.get(
        "/payments/admin/all",
        headers=payment_setup["rider"]
    )

    assert response.status_code == 403


def test_admin_payment_statistics(client, payment_setup):
    response = client.get(
        "/payments/admin/statistics",
        headers=payment_setup["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_payments"] == 1
    assert data["pending_payments"] == 1
    assert data["successful_payments"] == 0
    assert data["failed_payments"] == 0
    assert data["total_revenue"] == 0.0


def test_paid_payment_cannot_be_marked_failed(
    client, payment_setup
):
    db = next(client.app.dependency_overrides[get_db]())

    payment = db.query(Payment).filter(
        Payment.id == payment_setup["payment_id"]
    ).first()

    payment.status = "paid"
    db.commit()
    db.close()

    response = client.post(
        "/payments/failed",
        json={"razorpay_order_id": "order_test_123"},
        headers=payment_setup["rider"]
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Payment is already successful"
