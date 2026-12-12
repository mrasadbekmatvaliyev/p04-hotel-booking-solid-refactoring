"""SOLID BookingService depending solely on IReservationStore and INotificationSender."""

from __future__ import annotations

import threading

from interfaces import INotificationSender, IReservationStore
from models import BookingResult, Reservation, ReservationStatus, Room


class BookingService:
    def __init__(self, store: IReservationStore, notifier: INotificationSender) -> None:
        self._store = store
        self._notifier = notifier
        self._lock = threading.Lock()

    def search_available_rooms(self, night: str) -> list[Room]:
        if not night or not night.strip():
            return []
        with self._lock:
            return [
                room
                for room in self._store.list_rooms()
                if not self._store.has_active_booking(room.room_id, night)
            ]

    def book(
        self,
        room_id: str,
        night: str,
        guest_name: str,
        guest_count: int = 1,
    ) -> BookingResult:
        if not room_id or not night or not guest_name.strip() or guest_count != 1:
            return BookingResult(
                status="InvalidRequest",
                message="v1 allows 1 room, 1 night, non-empty guest name, and max 1 guest.",
            )

        clean_guest = guest_name.strip()
        with self._lock:
            if self._store.get_room(room_id) is None:
                return BookingResult(status="RoomNotFound", message=f"Unknown room {room_id}.")
            if self._store.has_active_booking(room_id, night):
                return BookingResult(
                    status="Unavailable",
                    message=f"Room {room_id} is already booked for {night}.",
                )

            reservation = Reservation(
                reservation_id=self._store.next_id(),
                room_id=room_id,
                night=night,
                guest_name=clean_guest,
                status=ReservationStatus.CONFIRMED,
            )
            self._store.save(reservation)
            self._notifier.send_confirmation(reservation)
            return BookingResult(
                status="Confirmed",
                reservation=reservation,
                message=f"Booked {room_id} for {night}.",
            )

    def view_booking(self, reservation_id: str) -> Reservation | None:
        with self._lock:
            return self._store.get(reservation_id)

    def cancel(self, reservation_id: str) -> BookingResult:
        with self._lock:
            reservation = self._store.get(reservation_id)
            if reservation is None:
                return BookingResult(status="NotFound", message=f"Reservation {reservation_id} not found.")
            if reservation.status == ReservationStatus.CANCELLED:
                return BookingResult(
                    status="AlreadyCancelled",
                    reservation=reservation,
                    message=f"Reservation {reservation_id} is already cancelled.",
                )
            reservation.status = ReservationStatus.CANCELLED
            self._store.save(reservation)
            return BookingResult(
                status="Cancelled",
                reservation=reservation,
                message=f"Cancelled reservation {reservation_id}.",
            )
