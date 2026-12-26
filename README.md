# Hotel Accommodation & Room Reservation System

A standalone software system for managing room inventories, checking date-range reservation conflicts, and computing meal plan tariffs.

## Structure
* `models.py`: HotelRoom, Guest, Reservation, and MealPlan definitions.
* `exceptions.py`: Hotel booking collisions, capacity, and check-in violations.
* `services.py`: Tariff pricing calculator and room reservation scheduler.
* `tests/`: Automated unit and calendar overlap test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
