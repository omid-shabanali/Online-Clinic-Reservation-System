# Online Clinic Reservation System

A UML-driven online clinic appointment reservation system built with **Django**, designed to model scheduling workflows, time-slot locking, discount handling, and payment state transitions with automated unit tests.

## Key Highlights
* **UML-Aligned Architecture:** Modeled across 8 UML diagrams (Use Case, Class, Sequence, Communication, State Machine, Activity, Component, and Deployment).
* **Core Booking & Locking Logic:** Manages `TimeSlot` availability/locking, `Appointment` lifecycle states (`PendingPayment`, `Confirmed`, `Cancelled`, `Completed`), discount validation, and payment outcomes.
* **Unit Testing:** Covers booking flows, slot locking/unlocking, and payment/rollback scenarios using Django's test suite.
* **Bilingual Documentation:** Includes full technical UML documentation in both English and Persian alongside diagram images.

## Project Documentation
* **English UML Documentation:** [docs/UML_Documentation_EN.pdf](docs/UML_Documentation_EN.pdf)
* **Persian UML Documentation:** [docs/UML_Documentation_FA.pdf](docs/UML_Documentation_FA.pdf)
* **UML Diagrams:** [docs/UML diagrams](docs/UML%20diagrams)

## Setup & Usage
1. Create and activate a virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Apply database migrations:
   ```bash
   python manage.py migrate
   ```
3. Run the test suite:
   ```bash
   python manage.py test
   ```
4. Start the development server:
   ```bash
   python manage.py runserver
   ```