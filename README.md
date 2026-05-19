Project Overview and Features
hair-store-api Hair E‑commerce API is a Django REST function‑based backend for selling hair products and hair maintenance items. It provides user authentication, product management, cart and checkout, likes, ratings, comments with replies, coupons, shipping addresses, payment integrations, blog and contact features, email subscriptions, and Swagger documentation.

Key features

User signup, login, profile with JWT authentication.

Products with variants for inches, sizes, and types, related products, images, and admin upload.

Cart add, list, update, remove, and persistent cart per user.

Likes toggle per product.

Ratings one rating per user per product with average rating calculation.

Comments threaded comments and replies on products and blog posts.

Orders snapshot items, shipping address, coupon application, order status, tx_ref and payment reference.

Coupons unique one‑time or reusable coupons with used_by tracking.

Payments Flutterwave and Paystack init and webhook handlers, payment transaction history, and receipt metadata.

Blog create, list, detail, comment, and admin management.

Contacts and Subscriptions contact messages and email subscriptions.

Swagger API docs at /swagger/ and /redoc/.

Admin full Django admin for products, orders, payments, coupons, blog, contacts, and users.

CI/CD GitHub Actions workflow to deploy to an Ubuntu server with Gunicorn, systemd, and Nginx.

Tech Stack and Architecture
Core technologies

Django 4.x and Django REST Framework for API.

PostgreSQL for production database.

Gunicorn as WSGI server and Nginx as reverse proxy.

drf-yasg for Swagger documentation.

djangorestframework-simplejwt for JWT authentication.

Requests for server side payment initialization.

Project layout

Code
myshop/
├─ manage.py
├─ myshop/ (settings, urls, wsgi)
├─ apps/
│  ├─ users/
│  ├─ products/
│  ├─ orders/
│  ├─ payments/
│  ├─ blog/
│  └─ contacts/
Design notes

Function based views are used for API endpoints to keep handlers explicit and easy to read.

Orders store a JSON snapshot of items to preserve historical pricing.

Payments are recorded in a Payment model for receipts and auditing.

Coupons track used_by users to enforce one‑time usage.

Setup and Local Development
Prerequisites

Python 3.10 or later, PostgreSQL, Git, virtualenv.

Create a PostgreSQL database and user.

Environment
Create a .env file at project root with required variables. Example keys

Code
DJANGO_SECRET_KEY
DEBUG
ALLOWED_HOSTS
POSTGRES_DB
POSTGRES_USER
POSTGRES_PASSWORD
POSTGRES_HOST
POSTGRES_PORT
FLUTTERWAVE_PUBLIC
FLUTTERWAVE_SECRET
PAYSTACK_SECRET
EMAIL_HOST
EMAIL_HOST_USER
EMAIL_HOST_PASSWORD
Install and run locally

bash
git clone <repo-url> myshop
cd myshop
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with real values
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py runserver
Access

API root at http://127.0.0.1:8000/

Swagger UI at http://127.0.0.1:8000/swagger/

Django admin at http://127.0.0.1:8000/admin/

API Endpoints
Authentication

POST /api/auth/signup/ register new user

POST /api/auth/login/ obtain JWT tokens

GET /api/auth/profile/ current user profile

Products

GET /api/products/ list products

GET /api/products/<pk>/ product detail

POST /api/products/<pk>/like/ toggle like

POST /api/products/<pk>/rate/ submit rating

POST /api/products/<pk>/comment/ comment on product

Cart and Orders

GET /api/orders/cart/ list cart items

POST /api/orders/cart/add/ add item to cart

POST /api/orders/coupon/apply/ validate coupon

POST /api/orders/checkout/init/ create order and return payment init info

GET /api/orders/addresses/ list and create shipping addresses

POST /api/orders/addresses/<pk>/default/ set default address

Payments

GET /api/payments/ list user payments

GET /api/payments/<pk>/ payment detail

POST /api/payments/webhook/flutterwave/ webhook for Flutterwave

POST /api/payments/webhook/paystack/ webhook for Paystack

Blog

GET /api/blog/ list posts

POST /api/blog/create/ create post (auth)

GET /api/blog/<pk>/ post detail

POST /api/blog/<pk>/comment/ comment on blog post

Contacts and Subscriptions

POST /api/contacts/contact/ submit contact message

POST /api/contacts/subscribe/ subscribe email

Documentation

GET /swagger/ Swagger UI

GET /redoc/ ReDoc

Notes

All endpoints that modify data require JWT authentication in the Authorization: Bearer <token> header.

Payment init endpoints return provider URLs or tokens for client side redirection.

Webhook endpoints are public and must be secured by verifying provider signatures in production.

Payments, Webhooks, and Receipts
Payment flow

Client calls POST /api/orders/checkout/init/ with shipping address and optional coupon.

Server creates an Order with status = pending and tx_ref.

Server returns payment initialization data for Flutterwave or Paystack.

Client completes payment on provider page.

Provider calls webhook endpoint.

Webhook verifies payload, creates or updates a Payment record, updates Order.status to paid, marks coupon used, clears cart, and triggers receipt email.

Webhook security

Verify provider signature headers or call provider verify endpoints before trusting payload.

Store provider secrets in environment variables and never commit them.

Receipt generation

Use Payment and Order data to generate a receipt.

Send receipt by email after webhook confirms successful payment. Use Django email backend or transactional email provider.

Deployment and CI/CD
Server prerequisites

Ubuntu 20.04 or 22.04, Python 3.10+, PostgreSQL, Nginx, Git.

Directory layout

Deploy to /srv/myshop with a Python virtual environment at /srv/myshop/venv.

Gunicorn systemd service
