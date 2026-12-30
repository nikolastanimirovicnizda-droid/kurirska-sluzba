# Courier Service Management System

A web application for a courier company that covers the full lifecycle of a shipment, from creation to delivery: clients create shipments and pay for delivery, dispatchers approve shipments and assign them to couriers, and couriers pick up and deliver them while every status change is recorded.

Built as a university project for the *Software Development* course (2026/2027), graded with full marks.

## Features

**Client**
- Create a shipment with up to three packages (weight, dimensions, description) and an optional cash-on-delivery amount
- Automatic price calculation based on a price list (delivery type and weight range) plus a surcharge for the recipient's zone
- View own shipments, full status history, invoice and cash-on-delivery details
- Delete a shipment while it is still new; pay the invoice after approval (simulated)

**Dispatcher**
- View all shipments with filtering by current status
- Approve new shipments
- Assign shipments to couriers, with a check against the courier's daily load capacity
- Cancel shipments before pickup (reason required)
- Record payouts of collected cash-on-delivery amounts to clients

**Courier**
- View assigned, unfinished shipments
- Update status only in the allowed order: picked up → out for delivery → delivered / failed delivery
- After three failed delivery attempts, the shipment is automatically returned to the sender
- Delivering a shipment with cash on delivery records the collection automatically

## Business rules (examples)

- Total shipment weight is limited to 30 kg; package dimensions must be positive and at most 300 cm
- A courier's assigned weight for the day plus the new shipment must not exceed their daily limit
- Status transitions are defined in one place and enforced on the server, not only in the UI
- Users can access only their own data; other users' records return 404
- All multi-table writes (shipment, packages, status, invoice) happen in a single transaction

## Tech stack

| Technology | Purpose |
|---|---|
| Python, Flask | routing, request handling, session-based login with roles |
| Jinja2 | HTML templates with inheritance |
| Flask-SQLAlchemy (ORM) | data models and queries |
| MariaDB + PyMySQL | relational database |
| Flask-WTF | CSRF protection for all forms |
| Werkzeug | password hashing |
| python-dotenv | configuration and secrets in `.env` |

## Data model

15 tables designed from an ER model, normalized to 3NF: clients, recipients, dispatchers, couriers, shipments, packages (composite primary key), status history, courier assignments, price list, zones, places, delivery types, invoices and cash-on-delivery records. The current status of a shipment is derived from its status history rather than stored separately.

Context diagram, data flow diagrams and the ER model are in the [`docs`](docs) folder.

## Getting started

Requirements: Python 3.14, MariaDB (e.g. XAMPP).

```bash
git clone https://github.com/nikolastanimirovicnizda-droid/kurirska-sluzba.git
cd kurirska-sluzba
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create the database and a database user (e.g. in phpMyAdmin):

```sql
CREATE DATABASE kurirska_sluzba CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'kurirska'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON kurirska_sluzba.* TO 'kurirska'@'localhost';
```

Copy `.env.example` to `.env` and set `SECRET_KEY` and `DB_PASSWORD`, then:

```bash
flask --app app init-db
flask --app app primer-podaci    # seed data and demo accounts
flask --app app run --debug
```

Open http://127.0.0.1:5000.

### Demo accounts

| Role | Username | Password |
|---|---|---|
| Client | `klijent` | `aleksandar11` |
| Dispatcher | `dispecer` | `dispecer123` |
| Courier | `kurir` | `kurir123` |

The user interface is in Serbian.

## Testing

Manual test log covering successful flows, invalid input, boundary values, business rule violations and access control: [`docs/provere.md`](docs/provere.md) (in Serbian).

## Author

Nikola Stanimirović
