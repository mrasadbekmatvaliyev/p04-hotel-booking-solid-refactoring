"""Pluggable INotificationSender implementations (Email, SMS for R6, Fake)."""

from __future__ import annotations

from interfaces import INotificationSender
from models import Reservation


class EmailNotificationSender(INotificationSender):
    def __init__(self) -> None:
        self.sent_messages: list[str] = []

    def send_confirmation(self, reservation: Reservation) -> None:
        self.sent_messages.append(
            f"[EMAIL] Confirmed {reservation.reservation_id}: "
            f"Room {reservation.room_id} on {reservation.night} for {reservation.guest_name}"
        )


class SmsNotificationSender(INotificationSender):
    def __init__(self) -> None:
        self.sent_messages: list[str] = []

    def send_confirmation(self, reservation: Reservation) -> None:
        self.sent_messages.append(
            f"[SMS] Confirmed {reservation.reservation_id}: "
            f"Room {reservation.room_id} ({reservation.night}) - {reservation.guest_name}"
        )


class FakeNotificationSender(INotificationSender):
    def __init__(self) -> None:
        self.sent_reservations: list[Reservation] = []

    def send_confirmation(self, reservation: Reservation) -> None:
        self.sent_reservations.append(reservation)
