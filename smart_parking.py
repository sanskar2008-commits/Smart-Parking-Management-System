
"""
SMART PARKING MANAGEMENT SYSTEM
Course: Computational Thinking and Programming (2026CSAE100)

A beginner-friendly, menu-driven Python project.
Data is stored persistently in CSV files in the same folder.
"""

import csv
import os
from datetime import datetime

SLOTS_FILE = "parking_slots.csv"
RECORDS_FILE = "parking_records.csv"
RATE_PER_HOUR = 20
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def initialize_files():
    """Create CSV files and default parking slots if they do not exist."""
    if not os.path.exists(SLOTS_FILE):
        with open(SLOTS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["slot_id", "status", "vehicle_number"])
            writer.writeheader()
            for number in range(1, 11):
                writer.writerow({
                    "slot_id": f"P{number:02d}",
                    "status": "Available",
                    "vehicle_number": ""
                })

    if not os.path.exists(RECORDS_FILE):
        with open(RECORDS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["vehicle_number", "owner_name", "slot_id",
                            "entry_time", "exit_time", "duration_hours", "fee", "status"]
            )
            writer.writeheader()


def read_csv(filename):
    """Read all rows from a CSV file and return them as dictionaries."""
    with open(filename, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(filename, fieldnames, rows):
    """Replace a CSV file with the supplied rows."""
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def get_vehicle_number():
    """Read and validate a vehicle registration number."""
    while True:
        number = input("Enter vehicle number: ").strip().upper().replace(" ", "")
        if len(number) >= 5 and number.isalnum():
            return number
        print("Invalid number. Use at least 5 letters/numbers (no special symbols).")


def get_owner_name():
    while True:
        name = input("Enter owner's name: ").strip()
        if name:
            return name
        print("Name cannot be empty.")


def find_active_record(vehicle_number, records):
    for record in records:
        if record["vehicle_number"] == vehicle_number and record["status"] == "Parked":
            return record
    return None


def show_slots():
    slots = read_csv(SLOTS_FILE)
    print("\n--- PARKING SLOT STATUS ---")
    for slot in slots:
        vehicle = slot["vehicle_number"] if slot["vehicle_number"] else "-"
        print(f'{slot["slot_id"]:5} | {slot["status"]:10} | Vehicle: {vehicle}')
    available = sum(1 for slot in slots if slot["status"] == "Available")
    print(f"\nAvailable: {available}/{len(slots)}")


def park_vehicle():
    slots = read_csv(SLOTS_FILE)
    records = read_csv(RECORDS_FILE)

    vehicle_number = get_vehicle_number()
    if find_active_record(vehicle_number, records):
        print("This vehicle is already parked. Duplicate entry is not allowed.")
        return

    available_slots = [slot for slot in slots if slot["status"] == "Available"]
    if not available_slots:
        print("Sorry, the parking area is full.")
        return

    owner_name = get_owner_name()
    # Automatic allocation: choose the first available slot in slot-number order.
    chosen_slot = available_slots[0]
    chosen_slot["status"] = "Occupied"
    chosen_slot["vehicle_number"] = vehicle_number

    entry_time = datetime.now().strftime(DATE_FORMAT)
    records.append({
        "vehicle_number": vehicle_number,
        "owner_name": owner_name,
        "slot_id": chosen_slot["slot_id"],
        "entry_time": entry_time,
        "exit_time": "",
        "duration_hours": "",
        "fee": "",
        "status": "Parked"
    })

    write_csv(SLOTS_FILE, ["slot_id", "status", "vehicle_number"], slots)
    write_csv(RECORDS_FILE, list(records[0].keys()) if records else [], records)
    print(f"\nVehicle parked successfully in slot {chosen_slot['slot_id']}.")
    print(f"Entry time: {entry_time}")


def calculate_fee(entry_time, exit_time):
    """Charge by started hour; minimum charge is one hour."""
    start = datetime.strptime(entry_time, DATE_FORMAT)
    end = datetime.strptime(exit_time, DATE_FORMAT)
    seconds = max(0, (end - start).total_seconds())
    hours = max(1, int((seconds + 3599) // 3600))
    return hours, hours * RATE_PER_HOUR


def exit_vehicle():
    records = read_csv(RECORDS_FILE)
    slots = read_csv(SLOTS_FILE)
    vehicle_number = get_vehicle_number()
    active_record = find_active_record(vehicle_number, records)

    if not active_record:
        print("No active parking record found for this vehicle.")
        return

    exit_time = datetime.now().strftime(DATE_FORMAT)
    hours, fee = calculate_fee(active_record["entry_time"], exit_time)
    active_record["exit_time"] = exit_time
    active_record["duration_hours"] = str(hours)
    active_record["fee"] = str(fee)
    active_record["status"] = "Exited"

    for slot in slots:
        if slot["slot_id"] == active_record["slot_id"]:
            slot["status"] = "Available"
            slot["vehicle_number"] = ""
            break

    write_csv(SLOTS_FILE, ["slot_id", "status", "vehicle_number"], slots)
    write_csv(RECORDS_FILE, list(records[0].keys()) if records else [], records)

    print("\n--- PARKING BILL ---")
    print(f"Vehicle       : {vehicle_number}")
    print(f"Owner         : {active_record['owner_name']}")
    print(f"Slot          : {active_record['slot_id']}")
    print(f"Entry time    : {active_record['entry_time']}")
    print(f"Exit time     : {exit_time}")
    print(f"Billable hours: {hours}")
    print(f"Rate          : Rs. {RATE_PER_HOUR}/hour")
    print(f"Total fee     : Rs. {fee}")


def search_vehicle():
    records = read_csv(RECORDS_FILE)
    vehicle_number = get_vehicle_number()
    matches = [r for r in records if r["vehicle_number"] == vehicle_number]
    if not matches:
        print("No records found.")
        return
    print("\n--- VEHICLE HISTORY ---")
    for record in matches:
        print(
            f'{record["vehicle_number"]} | {record["owner_name"]} | '
            f'{record["slot_id"]} | {record["entry_time"]} | '
            f'{record["status"]} | Fee: {record["fee"] or "Pending"}'
        )


def daily_report():
    records = read_csv(RECORDS_FILE)
    today = datetime.now().strftime("%Y-%m-%d")
    todays_records = [r for r in records if r["entry_time"].startswith(today)]
    exited = [r for r in todays_records if r["status"] == "Exited"]
    parked = [r for r in todays_records if r["status"] == "Parked"]
    revenue = sum(int(r["fee"] or 0) for r in exited)

    print("\n--- TODAY'S PARKING REPORT ---")
    print(f"Date                  : {today}")
    print(f"Total vehicle entries : {len(todays_records)}")
    print(f"Vehicles still parked : {len(parked)}")
    print(f"Vehicles exited       : {len(exited)}")
    print(f"Total revenue         : Rs. {revenue}")

    if exited:
        highest = max(exited, key=lambda r: int(r["fee"] or 0))
        print(f"Highest bill          : Rs. {highest['fee']} ({highest['vehicle_number']})")
    else:
        print("Highest bill          : No completed bills yet")


def main():
    initialize_files()
    while True:
        print("\n======================================")
        print("     SMART PARKING MANAGEMENT")
        print("======================================")
        print("1. View parking slots")
        print("2. Park a vehicle")
        print("3. Exit a vehicle / Generate bill")
        print("4. Search vehicle history")
        print("5. View daily report")
        print("6. Exit program")

        choice = input("Enter your choice (1-6): ").strip()
        if choice == "1":
            show_slots()
        elif choice == "2":
            park_vehicle()
        elif choice == "3":
            exit_vehicle()
        elif choice == "4":
            search_vehicle()
        elif choice == "5":
            daily_report()
        elif choice == "6":
            print("Thank you for using Smart Parking Management System.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
