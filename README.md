# P04 — Hotel Booking Refactoring for SOLID & Decoupled Interfaces

Refactors the P03 baseline around explicit abstractions (`IReservationStore`, `INotificationSender`) so `BookingService` obeys SRP, OCP, DIP, and ISP, and adds `SmsNotificationSender` (`R6`) and `FakeNotificationSender` with zero edits to `BookingService`.

## Run

```bash
python3 main.py --demo
python3 main.py --race
python3 -m unittest discover -s tests -v
```
