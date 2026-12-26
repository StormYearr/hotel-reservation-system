import pytest
from datetime import date
from models import HotelRoom, Guest, RoomCategory

@pytest.fixture
def deluxe_room():
    return HotelRoom(
        room_number="302",
        category=RoomCategory.DELUXE,
        base_rate_per_night=100.0,
        max_guests=3,
        is_ready_for_checkin=True
    )

@pytest.fixture
def standard_guest():
    return Guest(full_name="Elena Rostova", passport_number="P-550123", is_vip=False)

@pytest.fixture
def vip_guest():
    return Guest(full_name="Marcus Vance", passport_number="P-990412", is_vip=True)
