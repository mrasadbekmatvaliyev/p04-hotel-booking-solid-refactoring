"""Unit & SOLID compliance tests for P04 Hotel Booking."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from booking_service import BookingService
from models import ReservationStatus
from notifications import FakeNotificationSender, SmsNotificationSender
from store import InMemoryReservationStore


class P04SolidBookingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = InMemoryReservationStore()
        self.fake = FakeNotificationSender()
        self.service = BookingService(self.store, self.fake)

    def test_booking_and_fake_notifier_isolation(self) -> None:
        res = self.service.book("R101", "2026-12-10", "Ada", 1)
        self.assertEqual(res.status, "Confirmed")
        self.assertEqual(len(self.fake.sent_reservations), 1)
        self.assertEqual(self.fake.sent_reservations[0].room_id, "R101")

    def test_cancel_frees_room(self) -> None:
        res = self.service.book("R8", "2026-12-10", "Alan", 1)
        assert res.reservation is not None
        rid = res.reservation.reservation_id
        self.assertEqual(self.service.view_booking(rid).status, ReservationStatus.CONFIRMED)
        self.assertEqual(self.service.cancel(rid).status, "Cancelled")
        self.assertEqual(self.service.book("R8", "2026-12-10", "Grace", 1).status, "Confirmed")

    def test_ocp_sms_sender_without_editing_booking_service(self) -> None:
        source = (Path(__file__).resolve().parents[1] / "booking_service.py").read_text(encoding="utf-8")
        self.assertNotIn("EmailNotificationSender", source)
        self.assertNotIn("SmsNotificationSender", source)

        sms = SmsNotificationSender()
        sms_service = BookingService(InMemoryReservationStore(), sms)
        res = sms_service.book("R7", "2026-12-14", "Linus", 1)
        self.assertEqual(res.status, "Confirmed")
        self.assertEqual(len(sms.sent_messages), 1)
        self.assertTrue(sms.sent_messages[0].startswith("[SMS] Confirmed"))

    def test_concurrent_race(self) -> None:
        threads = 8
        barrier = threading.Barrier(threads)

        def attempt(i: int) -> str:
            barrier.wait()
            return self.service.book("R7", "2026-12-15", f"Guest-{i}", 1).status

        with ThreadPoolExecutor(max_workers=threads) as pool:
            statuses = list(pool.map(attempt, range(threads)))

        self.assertEqual(statuses.count("Confirmed"), 1)
        self.assertEqual(statuses.count("Unavailable"), threads - 1)


if __name__ == "__main__":
    unittest.main()
