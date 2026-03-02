# 🌱 Farmer Marketplace

A full-stack Django web application connecting local farmers directly with buyers.

## Features

- **Multi-role auth** – Farmer & Buyer accounts with verification workflow
- **Product Management** – Farmers can list products with multiple images, categories, pricing
- **Shopping Cart** – Persistent DB-backed cart for authenticated users
- **Checkout** – Delivery/pickup options, COD or online payment (simulated)
- **Order Management** – Full order lifecycle; farmers update status, buyers track orders
- **Reviews** – Only verified buyers who received goods can review
- **Search & Filter** – By name, category, price range, organic
- **Admin Panel** – Custom actions to approve farmers, manage orders
- **Modern UI** – Tailwind CSS with earthy green/terracotta theme, fully responsive

## Tech Stack

- Python 3.10+ / Django 4.2
- PostgreSQL
- Tailwind CSS (CDN)
- django-crispy-forms + crispy-tailwind
- django-imagekit + Pillow

## Setup

### 1. Clone & Install

```bash
cd farmer_marketplace
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database credentials and secret key
```

### 3. Database Setup

Create a PostgreSQL database:
```sql
CREATE DATABASE farmer_marketplace;
```

### 4. Run Migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

Visit http://localhost:8000

## Usage

### As Admin
- Go to `/admin/` to approve farmers, manage categories, view orders

### As Farmer
1. Sign up with "Farmer" account type
2. Complete verification at `/farmer/verification/`
3. Admin approves → you can list products
4. Manage products at `/farmer/products/`
5. Handle orders at `/farmer/orders/`

### As Buyer
1. Sign up with "Buyer" account type
2. Browse products at `/products/`
3. Add to cart, checkout, track orders

## Payment Integration

The project includes a simulated payment flow. To integrate real payments:
- **Stripe**: Add `stripe` to requirements, set `STRIPE_PUBLIC_KEY` and `STRIPE_SECRET_KEY` in `.env`, update `payment_simulation` view in `orders/views.py`
- **Razorpay**: Similarly add `razorpay` package and update the payment view

## Project Structure

```
farmer_marketplace/
├── accounts/     # Auth, user profiles, farmer verification
├── products/     # Categories, products, images
├── orders/       # Cart, checkout, orders, reviews
├── core/         # Base templates, homepage, context processors
└── farmer_marketplace/  # Django project settings
```
