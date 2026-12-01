# CabGo – Online Cab Booking Platform

## Overview

CabGo is an online cab booking platform that connects riders and drivers through a web application. Users can register and log in according to their roles, book rides, manage ride requests, make online payments, and track driver locations.

The platform includes separate interfaces for riders, drivers, and administrators.

## Features

### Rider
- User registration and login.
- Book rides by selecting pickup and drop locations.
- View ride details and ride history.
- Track driver location during an active ride.
- Make online payments using Razorpay.

### Driver
- Driver registration and login.
- View available ride requests.
- Accept and manage rides.
- Update ride status.
- Share live GPS location during an active ride.
- Manage driver profile and address proof details.

### Admin
- Admin login and dashboard.
- Manage platform users and rides.
- Review driver address proof submissions.
- View and manage payment information.

## Technologies Used

### Frontend
- Next.js
- React
- TypeScript
- Leaflet
- React Leaflet
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- JWT Authentication
- bcrypt and Passlib
- Razorpay
- Uvicorn
- pytest

## Project Structure

```text
cab-booking/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   └── utils/
│   ├── tests/
│   ├── alembic.ini
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   │   ├── admin/
│   │   ├── book/
│   │   ├── components/
│   │   ├── dashboard/
│   │   ├── driver/
│   │   ├── login/
│   │   └── register/
│   ├── lib/
│   ├── public/
│   ├── package.json
│   └── README.md
│
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Pratiksha-gui/cab-booking.git
cd cab-booking
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a Python virtual environment:

```bash
python -m venv venv
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend directory.

Configure the required database connection, authentication, and payment settings according to the backend application configuration.

Use your own PostgreSQL database credentials and Razorpay test credentials.

**Important:** Never commit `.env` files, passwords, secret keys, or private credentials to GitHub.

### 4. Database Migration

Make sure PostgreSQL is running and the configured database exists.

Run the database migrations:

```bash
alembic upgrade head
```

### 5. Start the Backend Server

From the backend directory, run:

```bash
uvicorn app.main:app --reload
```

Backend API:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 6. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env.local` file inside the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Start the frontend development server:

```bash
npm run dev
```

Open the application:

http://localhost:3000

## Running the Application

Start both servers:

- Backend: `http://127.0.0.1:8000`
- Frontend: `http://localhost:3000`

The frontend communicates with the backend through API requests.

## Payment Integration

CabGo uses Razorpay for online payment processing. Test credentials should be configured before testing payment functionality.

## Live Location Tracking

The application supports driver GPS location updates and rider-side tracking during active rides.



## API Reference

CabGo provides REST APIs using FastAPI. Interactive API documentation is available through Swagger UI and ReDoc.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Base URL

```text
http://127.0.0.1:8000
```

### Authentication

Protected endpoints require a JWT access token.

Include the token in the request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Authentication endpoints:

| Method | Endpoint | Access |
|---|---|---|
| POST | `/auth/register` | Public |
| POST | `/auth/login` | Public |

### User Management

| Method | Endpoint | Access |
|---|---|---|
| GET | `/users/admin/drivers` | Admin |
| GET | `/users/admin/all` | Admin |
| PATCH | `/users/admin/{user_id}/status` | Admin |
| POST | `/users/` | Admin |
| PUT | `/users/{user_id}` | Admin |
| GET | `/users/me` | Authenticated |
| GET | `/users/{user_id}` | Authenticated; self or admin |
| DELETE | `/users/{user_id}` | Admin |
| GET | `/users/me/profile` | Driver |
| PUT | `/users/me/profile` | Driver |
| POST | `/users/me/address-proof` | Driver |
| GET | `/users/admin/drivers/{driver_id}/address-proof` | Admin |
| PUT | `/users/admin/drivers/{driver_id}/address-proof/review` | Admin |
| GET | `/users/admin/statistics` | Admin |

### Ride Management

| Method | Endpoint | Access |
|---|---|---|
| POST | `/rides/` | Rider |
| GET | `/rides/available` | Driver |
| GET | `/rides/{ride_id}` | Authenticated |
| POST | `/rides/{ride_id}/accept` | Driver |
| POST | `/rides/{ride_id}/start` | Driver |
| POST | `/rides/{ride_id}/location` | Driver |
| POST | `/rides/{ride_id}/complete` | Driver |
| GET | `/rides/` | Authenticated |
| GET | `/rides/admin/all` | Admin |

### Payment Management

| Method | Endpoint | Access |
|---|---|---|
| POST | `/payments/create-order` | Rider |
| POST | `/payments/verify` | Rider |
| GET | `/payments/my-history` | Rider |
| GET | `/payments/admin/all` | Admin |
| GET | `/payments/admin/statistics` | Admin |

### API Testing

Developers can test API endpoints using Swagger UI at `/docs`.

The Swagger interface allows users to:
- View available API endpoints.
- Inspect request parameters and response schemas.
- Authorize requests using JWT authentication.
- Execute API requests and inspect responses.


## GitHub Repository

[CabGo – Online Cab Booking Platform](https://github.com/Pratiksha-gui/cab-booking)

## Author

Developed as a cab booking platform project.
