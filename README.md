# Stitch & Style: Premium Custom Tailoring System

*Where Fashion Meets Perfection*

Stitch & Style is a web-based tailor shop management system built with Django. It connects traditional tailoring with online shopping: customers browse, customize and order bespoke garments, while tailors manage inventory, materials and orders.

## Problem Statement

- Paper records lead to data loss, and handwritten measurements get misplaced.
- Manual inventory gives no real-time visibility.
- Verbal communication causes misunderstandings.
- Manual payments cause tracking errors.
- Customers cannot track their orders.

## Objectives

- Digitize tailoring operations
- Provide role-based access for customers, tailors and admins
- Track orders from placement to delivery
- Manage measurements with history
- Control fabric inventory in real time
- Process payments and generate receipts
- Generate business reports

## Key Features

- Separate login portals and role-based dashboards
- Digital storage of multiple measurement sets, with history
- Real-time order tracking and status updates
- Fabric inventory with restock alerts and profit margin calculation
- Payment options: Cash on Delivery, Credit/Debit Card, UPI and PayPal, with processing fee calculation
- Billing documents and sales reports

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS, Bootstrap, JavaScript, jQuery |
| Backend | Django, Django ORM |
| Database | SQLite / PostgreSQL |
| Other tools | PDF generation, PIL (image processing) |

## System Architecture

1. **Presentation layer:** HTML, CSS, JavaScript and Bootstrap
2. **Application layer:** Django views, models, templates and forms, plus authentication and API endpoints
3. **Data layer:** SQLite / PostgreSQL

## Modules

```mermaid
flowchart TD
    A[Authentication] --> C[Customer]
    A --> T[Tailor]
    A --> AD[Admin]
    A --> R[Reports]
    C --> O[Order]
    T --> O
    AD --> O
    R --> O
    O --> M[Measurement]
    O --> F[Fabric]
    O --> P[Payment]
    M --> DB[(Database)]
    F --> DB
    P --> DB
```

## Database Design

Main entities: User, Customer, Tailor, Dress Category, Fabric Type, Fabric, Measurement, Order, Notification and Payment.

## Installation

You need Python 3 and pip.

```bash
git clone <your-repository-url>
cd <project-folder>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser.

## Screens

- Customer Dashboard
- Tailor Dashboard
- Measurement Dashboard
- Fabric Inventory Management
- Payment Page
- Billing Document
- Sales Report

## Future Enhancements

- Mobile apps
- Online payment gateway integration
- WhatsApp notifications
- Barcode/RFID integration
- AI recommendations

## Author

**Yuvasri B**
