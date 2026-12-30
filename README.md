# Lumière Hotel Reservation System

A Python desktop application for booking rooms and managing a hotel. Guests can browse rooms by date, review prices, book a stay and look up or cancel a reservation. Staff can manage rooms, review occupancy for a chosen date and compare monthly and room-type reports.

Developed as a team project at Marmara University (Group 02). The interface is in Turkish.

## Run on Windows

Use Python 3.12 or later with Tkinter. Open PowerShell in the directory containing `main.py` and run

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Pillow loads the room photos. The interface uses the Windows maximized window state.

## Try the booking rules

1. Use fictional guest details to book a room for two nights.
2. Search for the same room on the second night. The active reservation blocks overlapping dates.
3. Search again starting on the checkout date. A new guest can check in that day.
4. Cancel the first booking and check availability again.

The local demo uses a fixed administrator login (`admin` / `admin123`) in `ui/admin_panel.py`. Use fictional data only. This login is for classroom demonstrations and does not protect real customer records.

## Project structure

- `main.py` starts the Tkinter application and switches between panels.
- `core/hotel.py` handles availability, reservations and JSON persistence.
- `models/` contains the room, customer and reservation data classes.
- `ui/` contains the guest and administrator interfaces.
- `assets/images/` holds room photos.
- `data/rooms.json` provides the starting inventory. Customer and reservation files are created locally and excluded from Git.
