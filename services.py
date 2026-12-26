from typing import List, Dict
from datetime import date
from exceptions import (
    ValidationError, RoomOccupiedError,
    ExceedsMaxOccupancyError, InvalidCheckInError
)
from models import (
    HotelRoom, Guest, Reservation,
    RoomCategory, MealPlan, ReservationStatus
)

class HotelTariffCalculator:
    MEAL_SURCHARGES = {
        MealPlan.ROOM_ONLY: 0.0,
        MealPlan.BED_AND_BREAKFAST: 20.0,
        MealPlan.ALL_INCLUSIVE: 60.0
    }

    CATEGORY_MULTIPLIERS = {
        RoomCategory.STANDARD: 1.0,
        RoomCategory.DELUXE: 1.4,
        RoomCategory.SUITE: 2.2
    }

    @classmethod
    def calculate_total_tariff(cls, room: HotelRoom, meal: MealPlan, nights: int, guest: Guest) -> float:
        if nights <= 0:
            raise ValidationError("Reservation requires at least 1 night.")

        multiplier = cls.CATEGORY_MULTIPLIERS.get(room.category, 1.0)
        nightly_base = room.base_rate_per_night * multiplier
        nightly_meal = cls.MEAL_SURCHARGES.get(meal, 0.0)

        total = (nightly_base + nightly_meal) * nights
        if guest.is_vip:
            total *= 0.85  # 15% VIP guest discount (applied on base + meal)

        return round(total, 2)


class ReservationManager:
    def __init__(self):
        self.rooms: Dict[str, HotelRoom] = {}
        self.reservations: List[Reservation] = []

    def register_room(self, room: HotelRoom) -> None:
        self.rooms[room.room_number] = room

    def create_reservation(self, room_number: str, guest: Guest, check_in: date, 
                           check_out: date, guests_count: int, meal: MealPlan) -> Reservation:
        if check_out <= check_in:
            raise ValidationError("Check-out date must occur after check-in date.")

        room = self.rooms.get(room_number)
        if not room:
            raise ValidationError(f"Room {room_number} does not exist.")

        if guests_count > room.max_guests:
            raise ExceedsMaxOccupancyError(f"Room allows maximum of {room.max_guests} guests.")

        # Check calendar date range overlap collision: (start1 < end2) and (end1 > start2)
        for existing in self.reservations:
            if existing.room_number == room_number and existing.status in {ReservationStatus.CONFIRMED, ReservationStatus.CHECKED_IN}:
                overlap = (check_in < existing.check_out) and (check_out > existing.check_in)
                if overlap:
                    raise RoomOccupiedError(f"Room {room_number} is already booked for this interval.")

        nights = (check_out - check_in).days
        total_amount = HotelTariffCalculator.calculate_total_tariff(room, meal, nights, guest)

        reservation = Reservation(
            room_number=room_number,
            guest_id=guest.id,
            check_in=check_in,
            check_out=check_out,
            guests_count=guests_count,
            meal_plan=meal,
            total_amount=total_amount,
            status=ReservationStatus.CONFIRMED
        )
        self.reservations.append(reservation)
        return reservation

    def check_in_guest(self, reservation_id: str, current_date: date) -> None:
        reservation = next((r for r in self.reservations if r.id == reservation_id), None)
        if not reservation:
            raise ValidationError("Reservation not found.")

        if current_date < reservation.check_in:
            raise InvalidCheckInError("Cannot check-in prior to booked start date.")

        room = self.rooms[reservation.room_number]
        if not room.is_ready_for_checkin:
            raise InvalidCheckInError("Room is currently being cleaned.")

        reservation.status = ReservationStatus.CHECKED_IN
