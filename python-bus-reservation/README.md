# Bus Reservation System (Python)

A console-based bus ticket booking app for a made-up transport company, **SwiftTravel**. I built it to practise Python logic: breaking a real problem into small parts and solving each one with clean code.

**Tools:** Python 3 (standard library only: `json`, `os`)

![Bus reservation demo](demo/demo.gif)

30-second demo video: [Bus_Reservation_Demo.mp4](demo/Bus_Reservation_Demo.mp4)

## The problem

When bookings are kept by hand, the same seat can be sold twice, fares get calculated wrongly and booking records get lost. This program fixes those problems.

## Features

- View buses with live seat count and waiting list size
- Seat map (booked seats shown as `[XX]`)
- Book a ticket with name, age, bus and seat checks
- Unique booking ID (ST1001, ST1002, ...)
- Fare by age: under 12 pays 50%, 60+ pays 70%, others pay full fare
- Cancel a booking, and the seat becomes free again
- **Waiting list:** if a bus is full, passengers can join a queue. When someone cancels, the first person in the queue gets the seat automatically
- Search by passenger name (partial match) or booking ID
- Bookings are saved to `bookings.json` and loaded again on the next start
- Wrong input (like "abc" for age) shows a message instead of crashing

## Python concepts used

| Concept | Where |
|---|---|
| Classes and objects | `Passenger`, `Bus`, `Booking` |
| Dictionary | all buses, all bookings (by booking ID) |
| List | waiting list (first come, first served) |
| Tuple | route, e.g. `("Pune", "Mumbai")` |
| Set | booked seats, so one seat can't be booked twice |
| List comprehension | available seats, search results |
| File handling | `save_data()` / `load_data()` with `with open()` and JSON |
| Exception handling | `try / except` for number input and the data file |

## How to run

```
python bus_reservation.py
```

Or in a Jupyter notebook (in the same folder):

```
%run bus_reservation.py
```

## Sample run

```
------------------------------------------------------------
ID     ROUTE             TIME       FARE     SEATS  WAITING
------------------------------------------------------------
B101   Pune-Mumbai       08:00 AM   Rs.450   10     0
B102   Pune-Nashik       09:30 AM   Rs.350   12     0
------------------------------------------------------------

Enter passenger name: Rahul Sharma
Enter age: abc
Invalid input. Please enter a number.
Enter age: 24
Enter journey ID (e.g. B101): B101
Select seat: 4

========================================
           BOOKING CONFIRMED
========================================
Booking ID : ST1001
Passenger  : Rahul Sharma
Age        : 24
Journey    : B101
Route      : Pune -> Mumbai
Seat       : 04
Fare       : Rs.450
Status     : CONFIRMED
========================================

        BUS B101

      [01] [02]
      [03] [XX]
      [05] [06]
      [07] [08]
      [09] [10]

Available: 01 02 03 05 06 07 08 09 10
Booked:    04
```
