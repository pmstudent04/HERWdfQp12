"""
Vehicle Service App
===================
A Python CLI application that demonstrates all Vehicle Service API operations
using the Vehicle Service Collection SDK.

Usage:
    python app.py
"""

import sys
import os
import json

# Add the SDK source to the path so it can be imported without installing
SDK_PATH = os.path.join(
    os.path.dirname(__file__),
    "postman", "sdks", "Collections SDKs",
    "Vehicle Service Collection", "python", "src"
)
sys.path.insert(0, SDK_PATH)

from vehicle_service_collection_sdk import VehicleServiceCollectionSdk
from vehicle_service_collection_sdk.models import CreateAVehicleRequest
from vehicle_service_collection_sdk.net.transport.request_error import RequestError

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_URL = os.environ.get("VEHICLE_SERVICE_BASE_URL", "http://localhost:3000")
API_KEY  = os.environ.get("VEHICLE_SERVICE_API_KEY", "")

# ---------------------------------------------------------------------------
# SDK client
# ---------------------------------------------------------------------------
sdk = VehicleServiceCollectionSdk(
    api_key=API_KEY or None,
    base_url=BASE_URL,
    timeout=10_000,
)

svc = sdk.vehicle_service_collection_sdk


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def pretty(label: str, data) -> None:
    """Print a labelled JSON block."""
    print(f"\n{'='*60}")
    print(f"  {label}")
    print('='*60)
    if data is None:
        print("  (no content)")
    else:
        try:
            print(json.dumps(data if isinstance(data, (dict, list)) else data, indent=2))
        except (TypeError, ValueError):
            print(data)


# ---------------------------------------------------------------------------
# Operations
# ---------------------------------------------------------------------------
def list_vehicles():
    """GET /vehicles — retrieve all vehicles."""
    print("\n[1] Listing all vehicles …")
    try:
        result = svc.get_all_vehicles()
        pretty("All Vehicles", result)
        return result
    except RequestError as exc:
        print(f"  ERROR {exc.status_code}: {exc}")
        return []


def create_vehicle(nick_name: str, vin: str, make: str, model: str, year: str, miles: int):
    """POST /vehicles — create a new vehicle."""
    print(f"\n[2] Creating vehicle '{nick_name}' …")
    body = CreateAVehicleRequest(
        nick_name=nick_name,
        vin=vin,
        make=make,
        model=model,
        year=year,
        miles=miles,
    )
    try:
        result = svc.create_a_vehicle(request_body=body)
        pretty("Created Vehicle", result)
        return result
    except RequestError as exc:
        print(f"  ERROR {exc.status_code}: {exc}")
        return None


def get_vehicle(vehicle_id: str):
    """GET /vehicles/{id} — retrieve a single vehicle."""
    print(f"\n[3] Retrieving vehicle id={vehicle_id} …")
    try:
        result = svc.retrieve_a_vehicle(id_=str(vehicle_id))
        pretty(f"Vehicle {vehicle_id}", result)
        return result
    except RequestError as exc:
        print(f"  ERROR {exc.status_code}: {exc}")
        return None


def update_vehicle(vehicle_id: str, **fields):
    """PATCH /vehicles/{id} — update vehicle fields."""
    print(f"\n[4] Updating vehicle id={vehicle_id} with {fields} …")
    body = CreateAVehicleRequest(**fields)
    try:
        result = svc.update_a_collection(request_body=body, id_=str(vehicle_id))
        pretty(f"Updated Vehicle {vehicle_id}", result)
        return result
    except RequestError as exc:
        print(f"  ERROR {exc.status_code}: {exc}")
        return None


def delete_vehicle(vehicle_id: str):
    """DELETE /vehicles/{id} — delete a vehicle."""
    print(f"\n[5] Deleting vehicle id={vehicle_id} …")
    try:
        svc.delete_a_vehicle(id_=str(vehicle_id))
        print(f"  Vehicle {vehicle_id} deleted successfully (204 No Content).")
    except RequestError as exc:
        print(f"  ERROR {exc.status_code}: {exc}")


# ---------------------------------------------------------------------------
# Demo workflow
# ---------------------------------------------------------------------------
def run_demo():
    """
    Runs a full CRUD demo against the Vehicle Service API:
      1. List all existing vehicles
      2. Create a new vehicle
      3. Retrieve the newly created vehicle
      4. Update the vehicle's mileage
      5. Delete the vehicle
      6. Confirm deletion by listing all vehicles again
    """
    print("\n" + "#"*60)
    print("  Vehicle Service — Full CRUD Demo")
    print(f"  Base URL : {BASE_URL}")
    print("#"*60)

    # 1. List existing vehicles
    list_vehicles()

    # 2. Create a new vehicle
    new_vehicle = create_vehicle(
        nick_name="The Lisa Marie",
        vin="4M2DV11W4RDJ53329",
        make="Mercury",
        model="Villager",
        year="1994",
        miles=159_864,
    )

    if new_vehicle is None:
        print("\n  Could not create vehicle — stopping demo.")
        return

    # Extract the ID from the response (dict or object)
    if isinstance(new_vehicle, dict):
        vehicle_id = new_vehicle.get("id")
    else:
        vehicle_id = getattr(new_vehicle, "id", None)

    if vehicle_id is None:
        print("\n  Created vehicle has no 'id' — stopping demo.")
        return

    # 3. Retrieve the vehicle
    get_vehicle(vehicle_id)

    # 4. Update mileage
    update_vehicle(vehicle_id, miles=160_000)

    # 5. Delete the vehicle
    delete_vehicle(vehicle_id)

    # 6. Confirm deletion
    print("\n[6] Confirming deletion — listing all vehicles again …")
    list_vehicles()

    print("\n" + "#"*60)
    print("  Demo complete!")
    print("#"*60 + "\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    run_demo()
