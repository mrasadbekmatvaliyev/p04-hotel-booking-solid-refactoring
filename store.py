"""In-memory implementation of IReservationStore."""

from __future__ import annotations

from interfaces import IReservationStore
from models import Reservation, ReservationStatus, Room, RoomType


class InMemoryReservationStore(IReservationStore):
    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {
            "R7": Room("R7", RoomType.STANDARD, max_guests=1),
            "R8": Room("R8", RoomType.DELUXE, max_guests=1),
            "R101": Room("R101", RoomType.STANDARD, max_guests=1),
        }
        self._reservations: dict[str, Reservation] = {}
        self._seq = 0

    def list_rooms(self) -> list[Room]:
        return list(self._rooms.values())

    def get_room(self, room_id: str) -> Room | None:
        return self._rooms.get(room_id)

    def has_active_booking(self, room_id: str, night: str) -> bool:
        return any(
            r.room_id == room_id and r.night == night and r.status == ReservationStatus.CONFIRMED
            for r in self._reservations.values()
        )

    def next_id(self) -> str:
        self._seq += 1
        return f"RES-{self._seq:03d}"

    def save(self, reservation: Reservation) -> None:
        self._reservations[reservation.reservation_id] = reservation

    def get(self, reservation_id: str) -> Reservation | None:
        return self._reservations.get(reservation_id)
