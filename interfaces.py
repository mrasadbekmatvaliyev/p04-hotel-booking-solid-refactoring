"""Abstractions (DIP/ISP) decoupling BookingService from storage & notification channels."""

from __future__ import annotations

from abc import ABC, abstractmethod

from models import Reservation, Room


class IReservationStore(ABC):
    @abstractmethod
    def list_rooms(self) -> list[Room]:
        raise NotImplementedError

    @abstractmethod
    def get_room(self, room_id: str) -> Room | None:
        raise NotImplementedError

    @abstractmethod
    def has_active_booking(self, room_id: str, night: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def save(self, reservation: Reservation) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, reservation_id: str) -> Reservation | None:
        raise NotImplementedError


class INotificationSender(ABC):
    @abstractmethod
    def send_confirmation(self, reservation: Reservation) -> None:
        raise NotImplementedError
