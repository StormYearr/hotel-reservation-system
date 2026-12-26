class HotelException(Exception):
    """Base domain exception for hotel system."""
    pass

class ValidationError(HotelException):
    pass

class RoomOccupiedError(HotelException):
    pass

class ExceedsMaxOccupancyError(HotelException):
    pass

class InvalidCheckInError(HotelException):
    pass
