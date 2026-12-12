#!/usr/bin/env python3
"""Composition root for P04 SOLID Hotel Booking application."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import threading

from booking_service import BookingService
from models import BookingResult
from notifications import EmailNotificationSender, SmsNotificationSender
from store import InMemoryReservationStore


def run_demo() -> int:
    email_notifier = EmailNotificationSender()
    service = BookingService(InMemoryReservationStore(), email_notifier)
    night = "2026-12-10"
    print("=== P04 SOLID Hotel Booking Demo ===")
    res = service.book("R101", night, "Ada Lovelace", 1)
    print("Email booking:", res.status, email_notifier.sent_messages)

    sms_notifier = SmsNotificationSender()
    sms_service = BookingService(InMemoryReservationStore(), sms_notifier)
    sms_res = sms_service.book("R7", night, "Linus Torvalds", 1)
    print("SMS booking (R6):", sms_res.status, sms_notifier.sent_messages)
    return 0


def run_race(threads: int = 10) -> int:
    notifier = EmailNotificationSender()
    service = BookingService(InMemoryReservationStore(), notifier)
    night = "2026-12-11"
    barrier = threading.Barrier(threads)

    def attempt(idx: int) -> BookingResult:
        barrier.wait()
        return service.book("R101", night, f"Guest-{idx}", 1)

    with ThreadPoolExecutor(max_workers=threads) as pool:
        results = list(pool.map(attempt, range(threads)))

    assert sum(1 for r in results if r.status == "Confirmed") == 1
    assert sum(1 for r in results if r.status == "Unavailable") == threads - 1
    assert len(notifier.sent_messages) == 1
    print("Race invariant PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="P04 SOLID Hotel Booking CLI")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--race", action="store_true")
    args = parser.parse_args()
    if not args.demo and not args.race:
        parser.print_help()
        return 0
    if args.demo:
        run_demo()
    if args.race:
        run_race()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
