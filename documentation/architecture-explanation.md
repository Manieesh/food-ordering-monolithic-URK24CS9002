# Monolithic Architecture — FoodExpress

## 1. Overview
FoodExpress is an Online Food Ordering Application implemented as a monolithic web application. The browser frontend communicates with one Flask application. All eight feature areas are part of the same backend codebase and run as one deployment unit. They use one shared SQLite database.

## 2. Architecture components
1. **Customer / Browser:** Customers register, browse restaurants and food, manage their basket, place orders and follow delivery progress.
2. **Frontend:** A responsive HTML, CSS and JavaScript interface served through Flask templates.
3. **Single Flask Application:** One Flask application handles HTTP routes, sessions, validation, business logic and database access.
4. **Eight application features:** User Management, Restaurant Management, Menu Management, Shopping Cart, Order Management, Payment Management, Order Tracking and Delivery Management.
5. **Shared Database:** SQLite stores users, restaurants, menu items, carts, orders, order items, payments and deliveries.

## 3. Feature responsibilities
- **User Management:** customer registration, login, logout and profile maintenance.
- **Restaurant Management:** administrator creates, edits and archives restaurant records; customers browse active restaurants.
- **Menu Management:** administrator maintains food names, descriptions, prices and availability; customers browse available menu items.
- **Shopping Cart:** authenticated customers add items, update quantities and remove items.
- **Order Management:** checkout validates the cart and creates an order plus order-item snapshots.
- **Payment Management:** records a simulated UPI/card payment or cash-on-delivery payment state. No real transaction is processed.
- **Order Tracking:** customers view order status, payment state and delivery state.
- **Delivery Management:** administrator assigns a delivery partner and phone number, then updates delivery progress.

## 4. Internal feature interaction
User Management establishes the customer session. Restaurant and Menu Management supply catalogue data. Shopping Cart stores selected item quantities. At checkout, Order Management reads the cart and creates order records in a database transaction. Payment Management records the selected simulated payment method. Delivery Management creates an initial delivery record. Order Tracking reads the joined order, payment and delivery information for the customer.

All communication is internal to one Flask application and the shared database. There are no independently deployed services or API gateway.

## 5. Database tables
| Table | Purpose |
|---|---|
| users | Customer accounts, profile data and administrator flag |
| restaurants | Restaurant name, cuisine, address and active state |
| menu_items | Food item, description, price, emoji and availability |
| cart_items | Customer cart and quantities |
| orders | Order owner, total, status and creation time |
| order_items | Snapshot of ordered item name, price and quantity |
| payments | Simulated method, amount and payment status |
| deliveries | Delivery partner, phone and delivery status |

## 6. Administrator access
The local classroom demo seeds an administrator account on first run. The Management section is visible only to an authenticated administrator. Restaurant, menu, order-status and delivery-management routes enforce the administrator flag. The seeded credentials are documented in the project README and must be changed before any public deployment.

## 7. Request flow
1. Customer opens the browser frontend.
2. JavaScript sends an HTTP request to a Flask route.
3. Flask validates the session and request.
4. The relevant feature logic reads or updates SQLite.
5. Flask returns HTML or JSON.
6. The browser updates the relevant page section.

## 8. Advantages and limitations
**Advantages:** simple local setup, one codebase, one deployment unit, straightforward internal communication and transactional order creation.

**Limitations:** the entire application scales as one unit; a backend outage affects all features; individual features cannot be deployed independently. The simulated payment flow is not a real payment gateway.

## 9. Technology
- Frontend: HTML5, CSS3, JavaScript
- Backend: Python and Flask
- Database: SQLite
- Architecture: Monolithic
