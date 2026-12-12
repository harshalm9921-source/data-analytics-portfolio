# Bus Reservation System - SwiftTravel
# Simple console project in Python
# Features: view buses, view seats, book, cancel, view booking,
#           search, waiting list, save/load data from file

import json
import os

DATA_FILE = "bookings.json"


class Passenger:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def to_dict(self):
        return {"name": self.name, "age": self.age}


class Bus:
    def __init__(self, bus_id, route, departure, arrival, total_seats, fare):
        self.bus_id = bus_id
        self.route = route              # tuple -> (from, to), route never changes
        self.departure = departure
        self.arrival = arrival
        self.total_seats = total_seats
        self.fare = fare
        self.booked_seats = set()       # set so the same seat can't be added twice
        self.waiting_list = []          # passengers waiting, first come first served

    def route_text(self):
        return f"{self.route[0]} -> {self.route[1]}"

    def available_seats(self):
        return [s for s in range(1, self.total_seats + 1) if s not in self.booked_seats]

    def is_full(self):
        return len(self.booked_seats) == self.total_seats


class Booking:
    def __init__(self, booking_id, passenger, bus_id, seat, fare, status="CONFIRMED"):
        self.booking_id = booking_id
        self.passenger = passenger
        self.bus_id = bus_id
        self.seat = seat
        self.fare = fare
        self.status = status

    def show(self, title="BOOKING DETAILS"):
        bus = buses[self.bus_id]
        print("=" * 40)
        print(title.center(40))
        print("=" * 40)
        print(f"Booking ID : {self.booking_id}")
        print(f"Passenger  : {self.passenger.name}")
        print(f"Age        : {self.passenger.age}")
        print(f"Journey    : {self.bus_id}")
        print(f"Route      : {bus.route_text()}")
        print(f"Seat       : {self.seat:02d}")
        print(f"Fare       : Rs.{self.fare}")
        print(f"Status     : {self.status}")
        print("=" * 40)

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "passenger": self.passenger.to_dict(),
            "bus_id": self.bus_id,
            "seat": self.seat,
            "fare": self.fare,
            "status": self.status,
        }


# ---------- data ----------

buses = {
    "B101": Bus("B101", ("Pune", "Mumbai"), "08:00 AM", "12:00 PM", 10, 450),
    "B102": Bus("B102", ("Pune", "Nashik"), "09:30 AM", "01:00 PM", 12, 350),
}

bookings = {}        # booking_id -> Booking
next_id = 1001       # booking ids start from ST1001


# ---------- input helpers ----------

def get_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Invalid input. Please enter a number.\n")


def get_age():
    while True:
        age = get_int("Enter age: ")
        if 0 < age <= 120:
            return age
        print("Age must be between 1 and 120.\n")


def get_bus():
    bus_id = input("Enter journey ID (e.g. B101): ").strip().upper()
    if bus_id not in buses:
        print("No bus found with this ID.")
        return None
    return buses[bus_id]


# ---------- main features ----------

def display_menu():
    print("\n" + "=" * 37)
    print("      BUS RESERVATION SYSTEM")
    print("=" * 37)
    print("1. View Buses")
    print("2. View Available Seats")
    print("3. Book Ticket")
    print("4. Cancel Ticket")
    print("5. View Booking")
    print("6. Search Passenger / Booking")
    print("7. Exit")


def view_buses():
    print("-" * 60)
    print(f"{'ID':<7}{'ROUTE':<18}{'TIME':<11}{'FARE':<9}{'SEATS':<7}{'WAITING'}")
    print("-" * 60)
    for bus in buses.values():
        route = f"{bus.route[0]}-{bus.route[1]}"
        print(f"{bus.bus_id:<7}{route:<18}{bus.departure:<11}"
              f"Rs.{bus.fare:<6}{len(bus.available_seats()):<7}{len(bus.waiting_list)}")
    print("-" * 60)


def view_seats():
    bus = get_bus()
    if not bus:
        return
    print(f"\n        BUS {bus.bus_id}\n")
    # two seats per row, booked seats shown as [XX]
    for seat in range(1, bus.total_seats + 1, 2):
        row = ""
        for s in (seat, seat + 1):
            if s <= bus.total_seats:
                row += "[XX] " if s in bus.booked_seats else f"[{s:02d}] "
        print("      " + row)

    available = " ".join(f"{s:02d}" for s in bus.available_seats())
    booked = " ".join(f"{s:02d}" for s in sorted(bus.booked_seats))
    print(f"\nAvailable: {available or 'None'}")
    print(f"Booked:    {booked or 'None'}")


def calculate_fare(base_fare, age):
    if age < 12:
        return base_fare * 0.5      # child - 50% off
    elif age >= 60:
        return base_fare * 0.7      # senior - 30% off
    else:
        return base_fare


def make_booking(passenger, bus, seat):
    global next_id
    booking_id = f"ST{next_id}"
    next_id += 1

    fare = round(calculate_fare(bus.fare, passenger.age))
    booking = Booking(booking_id, passenger, bus.bus_id, seat, fare)
    bookings[booking_id] = booking
    bus.booked_seats.add(seat)
    return booking


def book_ticket():
    name = input("Enter passenger name: ").strip().title()
    if not name:
        print("Name cannot be empty.")
        return
    age = get_age()
    bus = get_bus()
    if not bus:
        return

    passenger = Passenger(name, age)

    if bus.is_full():
        print("Sorry, this bus is full.")
        choice = input("Do you want to join the waiting list? (yes/no): ").strip().lower()
        if choice == "yes":
            bus.waiting_list.append(passenger)
            print(f"{name} added to waiting list. Position: {len(bus.waiting_list)}")
            save_data()
        return

    print("Available seats:", ", ".join(str(s) for s in bus.available_seats()))
    seat = get_int("Select seat: ")

    if seat < 1 or seat > bus.total_seats:
        print("This seat number does not exist on this bus.")
        return
    if seat in bus.booked_seats:
        print("Sorry, this seat is already booked.")
        return

    print("\nProcessing booking...\n")
    booking = make_booking(passenger, bus, seat)
    print("Booking successful!\n")
    booking.show("BOOKING CONFIRMED")
    save_data()


def cancel_ticket():
    booking_id = input("Enter Booking ID: ").strip().upper()
    booking = bookings.get(booking_id)

    if not booking:
        print("Booking not found.")
        return
    if booking.status == "CANCELLED":
        print("This booking is already cancelled.")
        return

    print("\nBooking found.")
    print(f"Passenger: {booking.passenger.name}")
    print(f"Seat: {booking.seat:02d}")

    choice = input("\nCancel booking? (yes/no): ").strip().lower()
    if choice != "yes":
        print("Cancellation stopped.")
        return

    bus = buses[booking.bus_id]
    booking.status = "CANCELLED"
    bus.booked_seats.discard(booking.seat)
    print("\nBooking cancelled successfully.")
    print(f"Seat {booking.seat:02d} is now available.")

    # if someone is waiting, give them this seat (first in line gets it)
    if bus.waiting_list:
        next_passenger = bus.waiting_list.pop(0)
        new_booking = make_booking(next_passenger, bus, booking.seat)
        print(f"\nSeat {booking.seat:02d} given to waiting passenger {next_passenger.name}.")
        new_booking.show("BOOKING CONFIRMED")

    save_data()


def view_booking():
    booking_id = input("Enter Booking ID: ").strip().upper()
    booking = bookings.get(booking_id)
    if booking:
        booking.show()
    else:
        print("Booking not found.")


def search_booking():
    text = input("Enter passenger name or booking ID: ").strip().lower()
    if not text:
        print("Please type something to search.")
        return

    results = [b for b in bookings.values()
               if text in b.passenger.name.lower() or text == b.booking_id.lower()]

    if not results:
        print("No matching booking found.")
        return

    print(f"\nSearch Results ({len(results)} found)")
    for b in results:
        print("-" * 39)
        print(f"Booking ID : {b.booking_id}")
        print(f"Passenger  : {b.passenger.name}")
        print(f"Journey    : {b.bus_id}")
        print(f"Seat       : {b.seat:02d}")
        print(f"Status     : {b.status}")
    print("-" * 39)


# ---------- file handling ----------

def save_data():
    data = {
        "next_id": next_id,
        "bookings": [b.to_dict() for b in bookings.values()],
        "waiting": {bid: [p.to_dict() for p in bus.waiting_list] for bid, bus in buses.items()},
    }
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except OSError:
        print("Warning: could not save data to file.")


def load_data():
    global next_id
    if not os.path.exists(DATA_FILE):
        return  # first run, nothing to load

    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        print("Warning: data file is damaged, starting fresh.")
        return

    next_id = data.get("next_id", 1001)

    for item in data.get("bookings", []):
        p = item["passenger"]
        booking = Booking(item["booking_id"], Passenger(p["name"], p["age"]),
                          item["bus_id"], item["seat"], item["fare"], item["status"])
        bookings[booking.booking_id] = booking
        if booking.status == "CONFIRMED":
            buses[booking.bus_id].booked_seats.add(booking.seat)

    for bus_id, people in data.get("waiting", {}).items():
        if bus_id in buses:
            buses[bus_id].waiting_list = [Passenger(p["name"], p["age"]) for p in people]


# ---------- main program ----------

def main():
    load_data()
    print(f"Welcome to SwiftTravel! ({len(bookings)} bookings loaded)")

    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_buses()
        elif choice == "2":
            view_seats()
        elif choice == "3":
            book_ticket()
        elif choice == "4":
            cancel_ticket()
        elif choice == "5":
            view_booking()
        elif choice == "6":
            search_booking()
        elif choice == "7":
            save_data()
            print("Data saved. Thank you for using SwiftTravel!")
            break
        else:
            print("Invalid choice. Please choose between 1 and 7.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        save_data()
        print("\nProgram closed. Data saved.")
