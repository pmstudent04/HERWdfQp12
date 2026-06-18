# Vehicle Service App

A Python CLI application that exercises every endpoint of the **Vehicle Service API** using the auto-generated **Vehicle Service Collection SDK**.

---

## Project Structure

```
.
├── app.py                  # Main application / CRUD demo
├── requirements.txt        # Runtime dependencies
├── index.yaml              # OpenAPI 3.0 specification
└── postman/
    ├── collections/
    │   ├── Vehicle Service Collection/
    │   └── Vehicle Service QA Testing Collection/
    ├── environments/
    └── sdks/
        └── Collections SDKs/
            └── Vehicle Service Collection/
                └── python/          # Generated SDK (source)
```

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python      | ≥ 3.9   |
| pip         | any     |

---

## Installation

```bash
# 1. Clone the repository (if you haven't already)
git clone <repo-url>
cd <repo-folder>

# 2. (Recommended) Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install runtime dependencies
pip install -r requirements.txt
```

> **Note:** The SDK itself is loaded directly from `postman/sdks/…/python/src` — no separate install step is needed.

---

## Configuration

The app reads two optional environment variables:

| Variable | Default | Description |
|---|---|---|
| `VEHICLE_SERVICE_BASE_URL` | `http://localhost:3000` | Base URL of the running Vehicle Service API |
| `VEHICLE_SERVICE_API_KEY`  | *(empty)*              | API key, if the server requires one |

Set them before running:

```bash
# Windows (PowerShell)
$env:VEHICLE_SERVICE_BASE_URL = "http://localhost:3000"
$env:VEHICLE_SERVICE_API_KEY  = "your-api-key"

# macOS / Linux
export VEHICLE_SERVICE_BASE_URL="http://localhost:3000"
export VEHICLE_SERVICE_API_KEY="your-api-key"
```

---

## Running the App

```bash
python app.py
```

The demo will:

1. **List** all existing vehicles (`GET /vehicles`)
2. **Create** a new vehicle (`POST /vehicles`)
3. **Retrieve** the newly created vehicle (`GET /vehicles/{id}`)
4. **Update** the vehicle's mileage (`PATCH /vehicles/{id}`)
5. **Delete** the vehicle (`DELETE /vehicles/{id}`)
6. **Confirm** deletion by listing all vehicles again

---

## API Endpoints

| Method   | Path               | SDK Method                                  |
|----------|--------------------|---------------------------------------------|
| `GET`    | `/vehicles`        | `svc.get_all_vehicles()`                    |
| `POST`   | `/vehicles`        | `svc.create_a_vehicle(request_body)`        |
| `GET`    | `/vehicles/{id}`   | `svc.retrieve_a_vehicle(id_)`               |
| `PATCH`  | `/vehicles/{id}`   | `svc.update_a_collection(request_body, id_)`|
| `DELETE` | `/vehicles/{id}`   | `svc.delete_a_vehicle(id_)`                 |

---

## SDK Usage (standalone)

```python
from vehicle_service_collection_sdk import VehicleServiceCollectionSdk
from vehicle_service_collection_sdk.models import CreateAVehicleRequest

sdk = VehicleServiceCollectionSdk(
    base_url="http://localhost:3000",
    api_key="your-api-key",   # optional
    timeout=10_000,
)
svc = sdk.vehicle_service_collection_sdk

# List all vehicles
vehicles = svc.get_all_vehicles()

# Create a vehicle
new_vehicle = svc.create_a_vehicle(
    request_body=CreateAVehicleRequest(
        nick_name="Road Runner",
        vin="1HGCM82633A123456",
        make="Honda",
        model="Accord",
        year="2003",
        miles=87_000,
    )
)

# Retrieve, update, delete
vehicle = svc.retrieve_a_vehicle(id_=new_vehicle["id"])
svc.update_a_collection(request_body=CreateAVehicleRequest(miles=88_000), id_=new_vehicle["id"])
svc.delete_a_vehicle(id_=new_vehicle["id"])
```

---

## Running Tests

The Postman QA Testing Collection can be run via the Postman CLI or Newman:

```bash
# Install Newman
npm install -g newman

# Run the QA collection
newman run "postman/collections/Vehicle Service QA Testing Collection" \
  --environment "postman/environments/Local.environment.yaml"
```

---

## License

See [LICENSE](LICENSE).
