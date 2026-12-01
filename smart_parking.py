import csv
import os
from datetime import datetime
from math import ceil

SLOTS_FILE = "parking_slots.csv"
RECORDS_FILE = "parking_records.csv"
RATE = 20
TOTAL_SLOTS = 10

def setup():
    if not os.path.exists(SLOTS_FILE):
        with open(SLOTS_FILE, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["slot_id", "status", "vehicle_number"])
            for i in range(1, TOTAL_SLOTS + 1):
                w.writerow([f"P{i:02}", "Available", ""])

    if not os.path.exists(RECORDS_FILE):
        with open(RECORDS_FILE, "w", newline="") as f:
            csv.writer(f).writerow(
                ["vehicle_number", "owner_name", "slot_id", "entry_time",
                 "exit_time", "hours", "fee", "status"])

def read_slots():
    with open(SLOTS_FILE, newline="") as f:
        return list(csv.DictReader(f))

def save_slots(slots):
    with open(SLOTS_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["slot_id", "status", "vehicle_number"])
        w.writeheader()
        w.writerows(slots)

def read_records():
    with open(RECORDS_FILE, newline="") as f:
        return list(csv.DictReader(f))

def save_records(records):
    fields = ["vehicle_number", "owner_name", "slot_id", "entry_time",
              "exit_time", "hours", "fee", "status"]
    with open(RECORDS_FILE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(records)

def view_slots():
    for slot in read_slots():
        print(slot["slot_id"], "-", slot["status"], slot["vehicle_number"])

def park_vehicle():
    vehicle = input("Vehicle number: ").strip().upper()
    owner = input("Owner name: ").strip()
    records = read_records()

    for r in records:
        if r["vehicle_number"] == vehicle and r["status"] == "Parked":
            print("This vehicle is already parked.")
            return

    slots = read_slots()
    for slot in slots:
        if slot["status"] == "Available":
            slot["status"] = "Occupied"
            slot["vehicle_number"] = vehicle
            save_slots(slots)
            records.append({
                "vehicle_number": vehicle, "owner_name": owner,
                "slot_id": slot["slot_id"],
                "entry_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "exit_time": "", "hours": "", "fee": "", "status": "Parked"
            })
            save_records(records)
            print("Vehicle parked in", slot["slot_id"])
            return
    print("Parking is full.")

def exit_vehicle():
    vehicle = input("Vehicle number: ").strip().upper()
    records = read_records()
    for r in records:
        if r["vehicle_number"] == vehicle and r["status"] == "Parked":
            start = datetime.strptime(r["entry_time"], "%Y-%m-%d %H:%M:%S")
            end = datetime.now()
            hours = max(1, ceil((end - start).total_seconds() / 3600))
            fee = hours * RATE
            r["exit_time"] = end.strftime("%Y-%m-%d %H:%M:%S")
            r["hours"], r["fee"], r["status"] = str(hours), str(fee), "Exited"
            slots = read_slots()
            for s in slots:
                if s["slot_id"] == r["slot_id"]:
                    s["status"], s["vehicle_number"] = "Available", ""
            save_slots(slots)
            save_records(records)
            print("Parking hours:", hours, "| Fee: Rs.", fee)
            return
    print("Active vehicle not found.")

def search_vehicle():
    vehicle = input("Vehicle number: ").strip().upper()
    found = False
    for r in read_records():
        if r["vehicle_number"] == vehicle:
            print(r)
            found = True
    if not found:
        print("No record found.")

def daily_report():
    today = datetime.now().strftime("%Y-%m-%d")
    records = read_records()
    today_records = [r for r in records if r["entry_time"].startswith(today)]
    parked = sum(r["status"] == "Parked" for r in today_records)
    revenue = sum(int(r["fee"] or 0) for r in today_records)
    print("Today's entries:", len(today_records))
    print("Vehicles still parked:", parked)
    print("Total revenue: Rs.", revenue)

def main():
    setup()
    while True:
        print("\\n--- SMART PARKING MANAGEMENT ---")
        print("1. View slots")
        print("2. Park vehicle")
        print("3. Exit vehicle and calculate bill")
        print("4. Search vehicle")
        print("5. Daily report")
        print("6. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            view_slots()
        elif choice == "2":
            park_vehicle()
        elif choice == "3":
            exit_vehicle()
        elif choice == "4":
            search_vehicle()
        elif choice == "5":
            daily_report()
        elif choice == "6":
            print("Thank you!")
            break
        else:
            print("Please enter a valid choice.")

if __name__ == "__main__":
    main()
