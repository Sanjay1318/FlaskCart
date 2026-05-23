# 🛒 Ecom.in — Full-Stack E-Commerce Web Application

A fully functional e-commerce web application built with **Flask**, **MySQL**, and **vanilla HTML/CSS/JS**. No frontend frameworks — everything runs with just Python and a browser.

---

## 📁 Project Structure

```
ecom_proj/
│
├── app.py                        # Flask backend — all routes and logic
├── schema.sql                    # MySQL database schema + seed data
├── README.md                     # This file
│
├── static/
│   └── images/
│       ├── placeholder.png       # Fallback image (add your own)
│       └── <product_id>/         # Auto-created folders for product images
│
└── templates/
    ├── index.html                # Landing page
    ├── user_login.html           # User login
    ├── user_register.html        # User registration
    ├── user_dashboard.html       # Product listing (shop)
    ├── product.html              # Single product detail page
    ├── cart.html                 # Shopping cart
    ├── checkout.html             # Checkout + order placement
    ├── admin_login.html          # Admin login
    ├── admin_dashboard.html      # Admin product management
    └── admin_edit_product.html   # Edit individual product
```

---

## ⚙️ Requirements

- Python 3.8+
- MySQL 8.0+
- pip packages:

```bash
pip install flask mysql-connector-python werkzeug
```

---

## 🚀 Setup Instructions

### Step 1 — Clone / Extract the project

Place the project folder anywhere on your machine.

### Step 2 — Set up the MySQL database

Open a terminal and run:

```bash
mysql -u root -p < schema.sql
```

This will:
- Drop and recreate `ecom_db` cleanly
- Create all tables (`admins`, `users`, `products`, `product_images`, `cart`, `orders`, `order_items`)
- Seed 19 real products with names, prices, brands, descriptions, stock and ratings

### Step 3 — Configure database credentials

Open `app.py` and update the `DB_CONFIG` block (around line 15):

```python
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",       # ← your MySQL username
    "password": "root",       # ← your MySQL password
    "database": "ecom_db"
}
```

### Step 4 — Add a placeholder image

Place a `placeholder.png` image (any simple image) at:

```
static/images/placeholder.png
```

This is shown when a product has no uploaded image.

### Step 5 — Run the app

```bash
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

---

## 🔐 Admin Credentials

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

Access admin panel at: **http://127.0.0.1:5000/admin**

---

## 👤 User Flow

1. Visit `/` — Landing page
2. Click **Start Shopping** → redirects to `/login`
3. Register at `/register` or log in at `/login`
4. Browse products at `/user_dashboard`
5. Click a product → `/product/<id>` for details
6. Add to cart → view cart at `/cart`
7. Checkout at `/checkout` → places order

---

## 🔧 Admin Flow

1. Visit `/admin` → Admin login
2. **Dashboard** — view all products, stats (total products, users, cart items, orders)
3. **Add Product** — click "＋ Add Product" button (top right of dashboard)
   - Product ID is **auto-generated** as `PRD-YYYYMMDD-XXXXX`
   - Upload multiple images, set price, original price (for discount %), category, brand, stock, rating
4. **Edit Product** — click "✏️ Edit" on any row
   - Update all fields
   - Manage images: set primary thumbnail, delete individual images
   - Upload additional images
5. **Delete Product** — click "🗑 Del" → confirm in modal
   - Removes product, all images from disk, and cart entries

---

## 🗄️ Database Tables

| Table           | Purpose                                      |
|----------------|----------------------------------------------|
| `admins`        | Admin login credentials                      |
| `users`         | Registered customers                         |
| `products`      | Product catalogue (with brand, rating, stock)|
| `product_images`| Multiple images per product (`img_url`, `is_primary`) |
| `cart`          | User cart items                              |
| `orders`        | Placed orders                                |
| `order_items`   | Line items per order                         |

### Key column names (product_images table)

| Column       | Type          | Description                    |
|-------------|---------------|--------------------------------|
| `id`         | INT (PK)      | Auto increment                 |
| `product_id` | VARCHAR(30)   | FK → products.product_id       |
| `img_url`    | VARCHAR(500)  | Path like `/static/images/...` |
| `is_primary` | TINYINT(1)    | 1 = shown as thumbnail         |

---

## 🛍️ Features

### User Side
- ✅ Register & login with session management
- ✅ Browse all products with search, category filter, and sort (newest, price, rating)
- ✅ Product detail page with image gallery, related products, stock status
- ✅ Add to cart (stock-checked), quantity stepper, remove items
- ✅ Order summary with free delivery calculation
- ✅ Checkout with delivery address form and payment method selection
- ✅ Order placement (reduces stock, clears cart)

### Admin Side
- ✅ Secure admin login with session
- ✅ Stats dashboard (products, users, cart items, orders)
- ✅ Search and filter products by name/brand/ID and category
- ✅ **Auto-generated unique Product IDs** (`PRD-YYYYMMDD-XXXXX`)
- ✅ Add product with multi-image upload, drag & drop support
- ✅ Edit all product fields (name, price, original price, brand, stock, rating, description, category)
- ✅ Manage product images (set primary, delete individual images)
- ✅ Delete product (removes from disk + DB + cart cascades)

### Design
- ✅ Responsive 2-row sticky navbar (search bar + category strip)
- ✅ Discount badges calculated from original vs current price
- ✅ Star ratings display
- ✅ Stock status pills (In Stock / Low Stock / Out of Stock)
- ✅ Dark premium theme for admin, clean light theme for users
- ✅ Flash messages for all actions

---

## 🔁 All Routes

| Method | Route                               | Description                   |
|--------|-------------------------------------|-------------------------------|
| GET    | `/`                                 | Landing page                  |
| GET    | `/login`                            | User login page               |
| POST   | `/user_login`                       | Process login                 |
| GET    | `/register`                         | Register page                 |
| POST   | `/register_user`                    | Create account                |
| POST   | `/logout`                           | Logout user                   |
| GET    | `/user_dashboard`                   | Product listing               |
| GET    | `/product/<pid>`                    | Product detail                |
| GET    | `/cart`                             | View cart                     |
| POST   | `/add_to_cart/<pid>`                | Add item to cart              |
| POST   | `/update_cart/<pid>`                | Update quantity               |
| POST   | `/remove_from_cart/<pid>`           | Remove item                   |
| GET/POST | `/checkout`                      | Checkout + place order        |
| GET    | `/admin`                            | Admin login page              |
| POST   | `/admin_login`                      | Process admin login           |
| POST   | `/admin_logout`                     | Logout admin                  |
| GET    | `/admin_dashboard`                  | Product management            |
| POST   | `/admin/add_product`                | Add new product               |
| GET/POST | `/admin/edit_product/<pid>`      | Edit product form + save      |
| POST   | `/admin/delete_product/<pid>`       | Delete product                |
| POST   | `/admin/delete_image/<img_id>`      | Delete a product image        |
| POST   | `/admin/set_primary/<img_id>/<pid>` | Set primary image             |

---

## 🛠️ Tech Stack

| Layer      | Technology                    |
|-----------|-------------------------------|
| Backend   | Python 3 + Flask              |
| Database  | MySQL 8 via mysql-connector   |
| Frontend  | HTML5, CSS3, Vanilla JS       |
| Fonts     | Google Fonts (DM Sans + Playfair Display) |
| Images    | Uploaded to `static/images/` via Werkzeug |

---

## ⚠️ Notes

- Passwords are stored in plain text (suitable for development/learning only). Use `bcrypt` for production.
- The `checkout.html` collects delivery address but does not process real payments — it places a mock order in the DB.
- Product IDs are auto-generated and cannot be changed after creation.
- Images are stored on disk under `static/images/<product_id>/`. Deleting a product removes its image folder.

---

## 📞 Default Test Account

Register any account via `/register`, or use the admin panel to explore.

**Admin:** `admin` / `admin123`

---

*Built with ❤️ using Flask + MySQL — Ecom.in © 2026*
