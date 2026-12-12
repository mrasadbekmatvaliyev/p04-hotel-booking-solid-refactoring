"""Domain models for P04 refactored Hotel Booking app."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RoomType(str, Enum):
    STANDARD = "Standard"
    DELUXE = "Deluxe"


class ReservationStatus(str, Enum):
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"


@dataclass(frozen=True)
class Room:
    room_id: str
    room_type: RoomType
    max_guests: int = 1


@dataclass
class Reservation:
    reservation_id: str
    room_id: str
    night: str
    guest_name: str
    status: ReservationStatus = ReservationStatus.CONFIRMED


@dataclass(frozen=True)
class BookingResult:
    status: str
    reservation: Reservation | None = None
    message: str = ""
