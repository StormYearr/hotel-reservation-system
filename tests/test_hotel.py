import pytest
from datetime import date
from exceptions import ValidationError, ExceedsMaxOccupancyError, RoomOccupiedError, InvalidCheckInError
from models import HotelRoom, RoomCategory, MealPlan, ReservationStatus
from services import HotelTariffCalculator, ReservationManager

@pytest.mark.parametrize("category,meal,nights,is_vip,expected", [
    (RoomCategory.STANDARD, MealPlan.ROOM_ONLY, 2, False, 160.0),          # (80*1.0 + 0) * 2
    (RoomCategory.DELUXE, MealPlan.BED_AND_BREAKFAST, 1, False, 132.0),    # (80*1.4 + 20) * 1
    (RoomCategory.SUITE, MealPlan.ALL_INCLUSIVE, 2, False, 472.0),         # (80*2.2 + 60) * 2
    (RoomCategory.STANDARD, MealPlan.ROOM_ONLY, 2, True, 136.0),           # 160 * 0.85 (VIP)
])
def test_tariff_calculation(category, meal, nights, is_vip, expected, deluxe_room, standard_guest):
    deluxe_room.category = category
    deluxe_room.base_rate_per_night = 80.0
    standard_guest.is_vip = is_vip
    tariff = HotelTariffCalculator.calculate_total_tariff(deluxe_room, meal, nights, standard_guest)
    assert tariff == expected


def test_exceeding_max_occupancy_raises(deluxe_room, standard_guest):
    manager = ReservationManager()
    manager.register_room(deluxe_room)

    with pytest.raises(ExceedsMaxOccupancyError):
        manager.create_reservation(
            room_number=deluxe_room.room_number,
            guest=standard_guest,
            check_in=date(2025, 6, 1),
            check_out=date(2025, 6, 5),
            guests_count=4,  # Room limit is 3
            meal=MealPlan.ROOM_ONLY
        )

def test_prevent_calendar_date_collision(deluxe_room, standard_guest):
    manager = ReservationManager()
    manager.register_room(deluxe_room)

    # First booking: June 1 to June 5
    manager.create_reservation(
        room_number=deluxe_room.room_number,
        guest=standard_guest,
        check_in=date(2025, 6, 1),
        check_out=date(2025, 6, 5),
        guests_count=2,
        meal=MealPlan.ROOM_ONLY
    )

    # Overlapping booking: June 3 to June 7
    with pytest.raises(RoomOccupiedError):
        manager.create_reservation(
            room_number=deluxe_room.room_number,
            guest=standard_guest,
            check_in=date(2025, 6, 3),
            check_out=date(2025, 6, 7),
            guests_count=1,
            meal=MealPlan.ROOM_ONLY
        )

def test_early_check_in_blocked(deluxe_room, standard_guest):
    manager = ReservationManager()
    manager.register_room(deluxe_room)

    res = manager.create_reservation(
        room_number=deluxe_room.room_number,
        guest=standard_guest,
        check_in=date(2025, 6, 10),
        check_out=date(2025, 6, 15),
        guests_count=1,
        meal=MealPlan.ROOM_ONLY
    )

    # Attempt checking in on June 8th
    with pytest.raises(InvalidCheckInError):
        manager.check_in_guest(res.id, current_date=date(2025, 6, 8))


def test_booking_4_guests_in_2_person_room_raises(standard_guest):
    manager = ReservationManager()
    room = HotelRoom(
        room_number="101",
        category=RoomCategory.STANDARD,
        base_rate_per_night=80.0,
        max_guests=2,
        is_ready_for_checkin=True
    )
    manager.register_room(room)

    with pytest.raises(ExceedsMaxOccupancyError):
        manager.create_reservation(
            room_number="101",
            guest=standard_guest,
            check_in=date(2025, 7, 1),
            check_out=date(2025, 7, 4),
            guests_count=4,
            meal=MealPlan.ROOM_ONLY
        )


def test_early_check_in_before_start_date_raises(deluxe_room, standard_guest):
    manager = ReservationManager()
    manager.register_room(deluxe_room)

    reservation = manager.create_reservation(
        room_number=deluxe_room.room_number,
        guest=standard_guest,
        check_in=date(2025, 7, 10),
        check_out=date(2025, 7, 15),
        guests_count=2,
        meal=MealPlan.BED_AND_BREAKFAST
    )

    with pytest.raises(InvalidCheckInError):
        manager.check_in_guest(reservation.id, current_date=date(2025, 7, 8))


def test_check_in_when_room_not_cleaned_raises(standard_guest):
    manager = ReservationManager()
    dirty_room = HotelRoom(
        room_number="205",
        category=RoomCategory.STANDARD,
        base_rate_per_night=80.0,
        max_guests=2,
        is_ready_for_checkin=False
    )
    manager.register_room(dirty_room)

    reservation = manager.create_reservation(
        room_number="205",
        guest=standard_guest,
        check_in=date(2025, 7, 10),
        check_out=date(2025, 7, 12),
        guests_count=1,
        meal=MealPlan.ROOM_ONLY
    )

    with pytest.raises(InvalidCheckInError):
        manager.check_in_guest(reservation.id, current_date=date(2025, 7, 10))


@pytest.mark.xfail(reason="Late check-out is not implemented yet")
def test_late_check_out_adds_fee_to_reservation_total(deluxe_room, standard_guest):
    manager = ReservationManager()
    manager.register_room(deluxe_room)

    reservation = manager.create_reservation(
        room_number=deluxe_room.room_number,
        guest=standard_guest,
        check_in=date(2025, 7, 10),
        check_out=date(2025, 7, 12),
        guests_count=1,
        meal=MealPlan.ROOM_ONLY
    )
    manager.check_in_guest(reservation.id, current_date=date(2025, 7, 10))
    original_total = reservation.total_amount
    expected_late_checkout_fee = 50.0

    manager.check_out_guest(reservation.id, current_date=date(2025, 7, 13))

    assert reservation.status is ReservationStatus.CHECKED_OUT
    assert reservation.total_amount == original_total + expected_late_checkout_fee
