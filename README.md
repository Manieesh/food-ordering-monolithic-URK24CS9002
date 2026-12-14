# FoodExpress — Online Food Ordering System

**Student:** Manieesh Kumar R  
**Register Number:** URK24CS9002  
**Architecture:** Monolithic  
**Repository:** https://github.com/Manieesh/food-ordering-monolithic-URK24CS9002

FoodExpress is a responsive online food ordering application built with one Flask backend and a shared SQLite database. The customer storefront supports browsing, cart, checkout and order tracking. A protected administrator workspace manages restaurants, menu items, order progress and delivery assignments.

## Eight assignment features

| # | Feature | Implementation |
|---:|---|---|
| 1 | User Management | Customer registration, login, logout and profile updates |
| 2 | Restaurant Management | Admin can create, edit and archive restaurants |
| 3 | Menu Management | Admin can create, edit and archive menu items; customers browse available items |
| 4 | Shopping Cart | Add items, change quantities and remove items |
| 5 | Order Management | Checkout creates an order and order-item records |
| 6 | Payment Management | Simulated UPI/card payment and cash-on-delivery status |
| 7 | Order Tracking | Customers see order progress and payment/delivery state |
| 8 | Delivery Management | Admin assigns delivery partner details and updates delivery status |

## Demo administrator account

- **Email:** `admin@foodexpress.local`
- **Password:** `Admin@123`

Use this account to open the Management section. It is a classroom demo credential: change it before any public or production deployment. Customer accounts can be created from the Sign in dialog.

## Architecture

Customer / Browser → HTML, CSS and JavaScript frontend → **one Flask application** containing all eight feature areas → shared SQLite database.

The application is a monolith: all backend features run in one Flask process and share the same database. No microservices or API gateway are used.

## Project structure

```text
food-ordering-monolithic-URK24CS9002/
├── README.md
├── app.py
├── requirements.txt
├── database/
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
├── documentation/
│   └── architecture-explanation.md
├── diagrams/
│   └── monolithic-architecture.png
└── screenshots/
```

## Run on Windows

1. Install Python 3.10 or newer.
2. Open the repository folder in VS Code.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start Flask:

   ```powershell
   python app.py
   ```

6. Visit http://127.0.0.1:5000.

The SQLite database is automatically created at `database/food_ordering.db`. The first run seeds a sample restaurant, menu items and the demo administrator.

## Suggested demonstration

1. Sign in with the demo administrator and show the Management section.
2. Add or edit a restaurant and menu item.
3. Log out and create a customer account.
4. Browse the menu and add items to the basket.
5. Change item quantities and complete checkout using a simulated payment.
6. Open My Orders and show the tracking information.
7. Sign back in as administrator; update the order status and assign a delivery partner.
8. Return to the customer account and refresh the order updates.

## Technology stack

- Frontend: HTML5, CSS3, JavaScript
- Backend: Python, Flask
- Database: SQLite
- Authentication: Flask sessions and Werkzeug password hashing

## Important notes

- Payment methods are simulated. No real payment is processed.
- The administrator credentials are for local academic demonstration only.
- Add genuine screenshots from your running application to the `screenshots/` folder before submission.
- Do not commit real customer information, secrets or production passwords.
