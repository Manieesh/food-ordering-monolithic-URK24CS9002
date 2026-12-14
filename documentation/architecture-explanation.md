# Monolithic Architecture — Food Ordering System

## 1. Overview

The Online Food Ordering Application is implemented using a monolithic architecture. The frontend sends HTTP requests to one Flask backend. All eight application features are part of the same Flask codebase and run as one application process. They share one SQLite database.

## 2. Architecture components

1. **Customer / Browser:** The customer opens the web application and performs ordering activities.
2. **Frontend:** HTML templates, CSS and JavaScript display the interface and call backend routes.
3. **Single Flask Application:** One Flask application handles routing, validation, sessions, business logic and database operations.
4. **Application features:** User Management, Restaurant Management, Menu Management, Shopping Cart, Order Management, Payment Management, Order Tracking and Delivery Management.
5. **Shared Database:** SQLite stores users, restaurants, menu items, cart items, orders, order items, payments and deliveries.

## 3. Internal feature interaction

- User Management creates the authenticated customer session.
- Restaurant and Menu Management provide restaurant and food information to the browser.
- Shopping Cart stores the customer's selected menu items and quantities.
- Order Management validates the cart and creates an order with order-item records.
- Payment Management records a simulated payment result for the order.
- Delivery Management creates delivery information for the placed order.
- Order Tracking reads the order and delivery state and displays the latest status.

These modules communicate through function calls and shared database access inside the same Flask application. They are not separate microservices and do not require an API gateway or message broker.

## 4. Database design

| Table | Purpose |
|---|---|
| users | Customer account and profile information |
| restaurants | Restaurant details and availability |
| menu_items | Food names, descriptions, prices and availability |
| cart_items | Customer cart and quantities |
| orders | Order owner, total and current status |
| order_items | Snapshot of each ordered item and its price |
| payments | Simulated payment method, amount and status |
| deliveries | Delivery assignment and delivery status |

## 5. Request flow

1. A customer opens the browser frontend.
2. The frontend sends an HTTP request to a Flask route.
3. The route invokes the relevant feature logic.
4. The feature reads or updates the shared SQLite database.
5. Flask returns an HTML page or JSON response.
6. The frontend updates the displayed information.

## 6. Advantages

- Simple to develop, run and demonstrate.
- One codebase and one deployment unit.
- Internal communication between features is straightforward.
- Shared database transactions can maintain order consistency.

## 7. Limitations

- The application is deployed as one unit.
- A failure in the application can affect all features.
- Scaling an individual feature independently is difficult.
- As the codebase grows, clear separation of feature functions becomes important.

## 8. Technology stack

- Frontend: HTML, CSS and JavaScript
- Backend: Python with Flask
- Database: SQLite
- Architecture: Monolithic

## 9. Diagram

The diagram should show Customer / Browser, Frontend, one Single Flask Application containing all eight features, and one Shared Database. The diagram is stored in the `diagrams/` folder.
