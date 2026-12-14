# Food Ordering System — Monolithic Architecture

**Student:** Manieesh Kumar R  
**Register Number:** URK24CS9002  
**Repository:** [food-ordering-monolithic-URK24CS9002](https://github.com/Manieesh/food-ordering-monolithic-URK24CS9002)

A web-based Online Food Ordering Application implemented as a **single Flask application** with one shared SQLite database. The project follows the structure and requirements in the assignment PDF.

## Required features

1. User Management — registration, login, logout and customer profile.
2. Restaurant Management — restaurant listing and restaurant information.
3. Menu Management — food items, descriptions and prices.
4. Shopping Cart — add, remove and update item quantities.
5. Order Management — checkout and order-detail generation.
6. Payment Management — simulated payment and payment status.
7. Order Tracking — view order status.
8. Delivery Management — delivery assignment and delivery-status updates.

## Architecture

Customer / Browser → HTML/CSS/JavaScript frontend → **one Flask application** containing all eight feature modules → shared SQLite database.

See `diagrams/monolithic-architecture.png` and `documentation/architecture-explanation.md`.

## Project structure

```text
food-ordering-monolithic-URK24CS9002/
├── README.md
├── app.py
├── requirements.txt
├── database/
├── templates/
├── static/
├── documentation/
│   └── architecture-explanation.md
├── diagrams/
│   └── monolithic-architecture.png
└── screenshots/
```

## Run locally (Windows)

1. Install Python 3.10 or newer.
2. Open this project folder in VS Code or a terminal.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   python app.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

The SQLite database is created automatically at `database/food_ordering.db` on first run. Sample restaurant and menu data are seeded automatically.

## Demo flow

Register an account → log in → browse menu → add items to cart → checkout using the simulated payment option → view order tracking. Delivery and order status management endpoints are available for demonstration.

## Notes

- Payments are simulated; no real payment gateway or money transfer is involved.
- This is an academic demonstration application, not a production payment or delivery platform.
- Do not commit real passwords, API keys or private customer data.
- Add genuine application screenshots to `screenshots/` after running and testing locally.

## Technology

Python, Flask, SQLite, HTML, CSS and vanilla JavaScript.
