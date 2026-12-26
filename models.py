from dataclasses import dataclass, field
from enum import Enum
from datetime import date
from typing import Optional
import uuid

class RoomCategory(Enum):
    STANDARD = "standard"
    DELUXE = "deluxe"
    SUITE = "suite"
    PRESIDENTIAL_SUITE = "presidential_suite"
    
class MealPlan(Enum):
    ROOM_ONLY = "room_only"
    BED_AND_BREAKFAST = "bed_and_breakfast"
    ALL_INCLUSIVE = "all_inclusive"

class ReservationStatus(Enum):
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"
    CANCELLED = "cancelled"

@dataclass
class HotelRoom:
    room_number: str = "101"
    category: RoomCategory = RoomCategory.STANDARD
    base_rate_per_night: float = 80.0
    max_guests: int = 2
    is_ready_for_checkin: bool = True

@dataclass
class Guest:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    passport_number: str = ""
    is_vip: bool = False

@dataclass
class Reservation:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    room_number: str = ""
    guest_id: str = ""
    check_in: date = field(default_factory=date.today)
    check_out: date = field(default_factory=date.today)
    guests_count: int = 1
    meal_plan: MealPlan = MealPlan.ROOM_ONLY
    total_amount: float = 0.0
    status: ReservationStatus = ReservationStatus.CONFIRMED

    @property
    def nights_count(self) -> int:
        return max(1, (self.check_out - self.check_in).days)
