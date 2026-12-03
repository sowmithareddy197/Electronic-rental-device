from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import create_engine, text
from pathlib import Path
import os

# ============================================================
# APP
# ============================================================

app = FastAPI(
    title="Electronic Device Rental Management System",
    description="API for managing electronic device rentals",
    version="1.0.0"
)


# ============================================================
# DATABASE
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:28221907@localhost/electronic_rental"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# ============================================================
# FRONTEND
# ============================================================

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


# ============================================================
# MODELS
# ============================================================

class RentalRequest(BaseModel):
    user_id: int
    product_id: int
    rental_date: str
    rental_duration: str
    rental_status: str
    rental_amount: float


class CustomerLoginRequest(BaseModel):
    email: str
    password: str


class SellerLoginRequest(BaseModel):
    email: str
    password: str


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


# ============================================================
# TEST DATABASE
# ============================================================

@app.get("/db-test")
def db_test():

    try:
        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "message": "FastAPI connected to MySQL successfully"
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(e)}"
        )


# ============================================================
# PRODUCTS
# ============================================================
@app.get("/api/products")
def get_products():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT
                        p.product_id,
                        p.product_name,
                        p.category_id,
                        c.category_name,
                        p.brand_id,
                        b.brand_name,
                        p.rental_price,
                        p.price_week,
                        p.price_month,
                        p.price_3_months,
                        p.price_6_months,
                        p.seller_id,
                        ds.ram,
                        ds.storage,
                        ds.display,
                        ds.battery,
                        ds.processor
                    FROM products p
                    LEFT JOIN categories c
                        ON p.category_id = c.category_id
                    LEFT JOIN brands b
                        ON p.brand_id = b.brand_id
                    LEFT JOIN device_specifications ds
                        ON p.product_id = ds.product_id
                    ORDER BY p.product_id
                """)
            )
            return [dict(row._mapping) for row in result]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unable to load products: {str(e)}")


# ============================================================
# PRODUCTS PAGE
# ============================================================

@app.get("/products")
def products_page():
    return FileResponse(FRONTEND_DIR / "products.html")


@app.get("/products.html")
def products_html_page():
    return FileResponse(FRONTEND_DIR / "products.html")


# ============================================================
# CATEGORIES
# ============================================================

@app.get("/categories")
def get_categories():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        category_id,
                        category_name
                    FROM categories
                    ORDER BY category_id
                """)
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load categories: {str(e)}"
        )


# ============================================================
# BRANDS
# ============================================================

@app.get("/brands")
def get_brands():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        brand_id,
                        brand_name
                    FROM brands
                    ORDER BY brand_id
                """)
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load brands: {str(e)}"
        )


# ============================================================
# USERS
# ============================================================

@app.get("/api/users")
def get_users():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        user_id,
                        name,
                        email,
                        `phone no` AS phone,
                        role
                    FROM users
                    ORDER BY user_id
                """)
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load users: {str(e)}"
        )


@app.get("/users")
def users_page():
    return FileResponse(FRONTEND_DIR / "users.html")


# ============================================================
# SELLERS LIST
# ============================================================

@app.get("/api/sellers")
def get_sellers():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        s.seller_id,
                        s.user_id,
                        u.name AS seller_name,
                        u.email,
                        u.`phone no` AS phone
                    FROM sellers s
                    JOIN users u
                        ON s.user_id = u.user_id
                    ORDER BY s.seller_id
                """)
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load sellers: {str(e)}"
        )


@app.get("/sellers")
def sellers_page():
    return FileResponse(FRONTEND_DIR / "sellers.html")


# ============================================================
# SELLER LOGIN PAGE
# ============================================================

@app.get("/seller-login.html")
def seller_login_page():
    return FileResponse(FRONTEND_DIR / "seller-login.html")


# ============================================================
# CUSTOMER LOGIN PAGE
# ============================================================

@app.get("/customer-login.html")
def customer_login_page():
    return FileResponse(FRONTEND_DIR / "customer-login.html")


# ============================================================
# SELLER LOGIN
# ============================================================

@app.post("/api/seller-login")
def seller_login(data: SellerLoginRequest):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        u.user_id,
                        u.name,
                        u.email,
                        u.password,
                        u.role,
                        s.seller_id
                    FROM users u

                    JOIN sellers s
                        ON u.user_id = s.user_id

                    WHERE u.email = :email
                      AND u.role = 'seller'
                """),
                {
                    "email": data.email
                }
            )

            seller = result.fetchone()

            if not seller:

                raise HTTPException(
                    status_code=401,
                    detail="Invalid seller email or password"
                )

            if seller.password != data.password:

                raise HTTPException(
                    status_code=401,
                    detail="Invalid seller email or password"
                )

            return {
                "message": "Seller login successful",
                "seller_id": seller.seller_id,
                "user_id": seller.user_id,
                "seller_name": seller.name,
                "email": seller.email
            }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Seller login failed: {str(e)}"
        )


# ============================================================
# CUSTOMER LOGIN
# ============================================================

@app.post("/api/customer-login")
def customer_login(data: CustomerLoginRequest):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        user_id,
                        name,
                        email,
                        password,
                        role
                    FROM users
                    WHERE email = :email
                      AND role = 'customer'
                """),
                {
                    "email": data.email
                }
            )

            customer = result.fetchone()

            if not customer:

                raise HTTPException(
                    status_code=401,
                    detail="Invalid customer email or password"
                )

            if customer.password != data.password:

                raise HTTPException(
                    status_code=401,
                    detail="Invalid customer email or password"
                )

            return {
                "message": "Customer login successful",
                "user_id": customer.user_id,
                "name": customer.name,
                "email": customer.email
            }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Customer login failed: {str(e)}"
        )


# ============================================================
# RENTALS PAGE
# ============================================================

@app.get("/rentals")
def rentals_page():
    return FileResponse(FRONTEND_DIR / "rentals.html")


# ============================================================
# GET ALL RENTALS
# ============================================================

@app.get("/api/rentals")
def get_rentals():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        r.rental_id,
                        r.user_id,
                        u.name AS customer_name,
                        u.`phone no` AS customer_phone,

                        r.product_id,
                        p.product_name,

                        r.rental_date,
                        r.rental_duration,
                        r.rental_status,
                        r.rental_amount,
                        r.return_date

                    FROM rentals r

                    JOIN users u
                        ON r.user_id = u.user_id

                    JOIN products p
                        ON r.product_id = p.product_id

                    ORDER BY r.rental_id DESC
                """)
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load rentals: {str(e)}"
        )


# ============================================================
# CREATE RENTAL
# ============================================================

@app.post("/rentals")
def create_rental(data: RentalRequest):

    try:

        with engine.connect() as connection:

            # Check user
            user_result = connection.execute(
                text("""
                    SELECT user_id
                    FROM users
                    WHERE user_id = :user_id
                """),
                {
                    "user_id": data.user_id
                }
            )

            user = user_result.fetchone()

            if not user:

                raise HTTPException(
                    status_code=404,
                    detail="Customer not found"
                )

            # Check product
            product_result = connection.execute(
                text("""
                    SELECT product_id
                    FROM products
                    WHERE product_id = :product_id
                """),
                {
                    "product_id": data.product_id
                }
            )

            product = product_result.fetchone()

            if not product:

                raise HTTPException(
                    status_code=404,
                    detail="Product not found"
                )

            connection.execute(
                text("""
                    INSERT INTO rentals
                    (
                        user_id,
                        product_id,
                        rental_date,
                        rental_duration,
                        rental_status,
                        rental_amount
                    )
                    VALUES
                    (
                        :user_id,
                        :product_id,
                        :rental_date,
                        :rental_duration,
                        :rental_status,
                        :rental_amount
                    )
                """),
                {
                    "user_id": data.user_id,
                    "product_id": data.product_id,
                    "rental_date": data.rental_date,
                    "rental_duration": data.rental_duration,
                    "rental_status": data.rental_status,
                    "rental_amount": data.rental_amount
                }
            )

            connection.commit()

        return {
            "message": "Rental created successfully"
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to create rental: {str(e)}"
        )


# ============================================================
# MY ORDERS
# ============================================================

@app.get("/api/my-orders/{user_id}")
def get_my_orders(user_id: int):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        r.rental_id,
                        r.product_id,
                        p.product_name,

                        r.rental_date,
                        r.rental_duration,
                        r.rental_status,
                        r.rental_amount,
                        r.return_date

                    FROM rentals r

                    JOIN products p
                        ON r.product_id = p.product_id

                    WHERE r.user_id = :user_id

                    ORDER BY r.rental_id DESC
                """),
                {
                    "user_id": user_id
                }
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load orders: {str(e)}"
        )


@app.get("/api/my-orders")
def get_my_orders_default():

    # Demo fallback
    user_id = 1

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        r.rental_id,
                        r.product_id,
                        p.product_name,

                        r.rental_date,
                        r.rental_duration,
                        r.rental_status,
                        r.rental_amount,
                        r.return_date

                    FROM rentals r

                    JOIN products p
                        ON r.product_id = p.product_id

                    WHERE r.user_id = :user_id

                    ORDER BY r.rental_id DESC
                """),
                {
                    "user_id": user_id
                }
            )

            return [
                dict(row._mapping)
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load orders: {str(e)}"
        )


# ============================================================
# MY ORDERS PAGE
# ============================================================

@app.get("/my-orders.html")
def my_orders_page():
    return FileResponse(FRONTEND_DIR / "my-orders.html")


# ============================================================
# CUSTOMER REQUEST RETURN
# ============================================================

@app.put("/rentals/{rental_id}/request-return")
def request_return(rental_id: int):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        rental_id,
                        rental_status
                    FROM rentals
                    WHERE rental_id = :rental_id
                """),
                {
                    "rental_id": rental_id
                }
            )

            rental = result.fetchone()

            if not rental:

                raise HTTPException(
                    status_code=404,
                    detail="Rental not found"
                )

            current_status = (
                rental.rental_status or ""
            ).strip().lower()

            if current_status == "returned":

                raise HTTPException(
                    status_code=400,
                    detail="Product is already returned"
                )

            if current_status == "return requested":

                raise HTTPException(
                    status_code=400,
                    detail="Return request already submitted"
                )

            connection.execute(
                text("""
                    UPDATE rentals
                    SET rental_status = 'Return Requested'
                    WHERE rental_id = :rental_id
                """),
                {
                    "rental_id": rental_id
                }
            )

            connection.commit()

        return {
            "message": "Return request submitted successfully",
            "rental_id": rental_id
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to request return: {str(e)}"
        )


# ============================================================
# SELLER DASHBOARD
# ============================================================

@app.get("/api/seller-dashboard/{seller_id}")
def seller_dashboard(seller_id: int):

    try:

        with engine.connect() as connection:

            # ------------------------------------------------
            # SELLER
            # ------------------------------------------------

            seller_result = connection.execute(
                text("""
                    SELECT
                        s.seller_id,
                        s.user_id,
                        u.name AS seller_name,
                        u.email,
                        u.`phone no` AS phone

                    FROM sellers s

                    JOIN users u
                        ON s.user_id = u.user_id

                    WHERE s.seller_id = :seller_id
                """),
                {
                    "seller_id": seller_id
                }
            )

            seller = seller_result.fetchone()

            if not seller:

                raise HTTPException(
                    status_code=404,
                    detail="Seller not found"
                )


            # ------------------------------------------------
            # SELLER PRODUCTS
            # ------------------------------------------------

            products_result = connection.execute(
                text("""
                    SELECT
                        p.product_id,
                        p.product_name,
                        c.category_name,
                        b.brand_name,

                        p.price_week,
                        p.price_month,
                        p.price_3_months,
                        p.price_6_months

                    FROM products p

                    JOIN categories c
                        ON p.category_id = c.category_id

                    LEFT JOIN brands b
                        ON p.brand_id = b.brand_id

                    WHERE p.seller_id = :seller_id

                    ORDER BY p.product_id
                """),
                {
                    "seller_id": seller_id
                }
            )

            products = [
                dict(row._mapping)
                for row in products_result
            ]


            # ------------------------------------------------
            # SELLER RENTALS
            # ------------------------------------------------

            rentals_result = connection.execute(
                text("""
                    SELECT
                        r.rental_id,
                        r.product_id,
                        p.product_name,

                        u.name AS customer_name,
                        u.`phone no` AS customer_phone,

                        r.rental_date,
                        r.rental_duration,
                        r.rental_status,
                        r.rental_amount,
                        r.return_date

                    FROM rentals r

                    JOIN products p
                        ON r.product_id = p.product_id

                    JOIN users u
                        ON r.user_id = u.user_id

                    WHERE p.seller_id = :seller_id

                    ORDER BY r.rental_id DESC
                """),
                {
                    "seller_id": seller_id
                }
            )

            rentals = [
                dict(row._mapping)
                for row in rentals_result
            ]


            return {
                "seller": dict(seller._mapping),
                "products": products,
                "rentals": rentals
            }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to load seller dashboard: {str(e)}"
        )


# ============================================================
# SELLER CONFIRM RETURN
# ============================================================

@app.put("/seller/confirm-return/{rental_id}")
def seller_confirm_return(rental_id: int):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        rental_id,
                        rental_status
                    FROM rentals
                    WHERE rental_id = :rental_id
                """),
                {
                    "rental_id": rental_id
                }
            )

            rental = result.fetchone()

            if not rental:

                raise HTTPException(
                    status_code=404,
                    detail="Rental not found"
                )

            current_status = (
                rental.rental_status or ""
            ).strip().lower()

            if current_status != "return requested":

                raise HTTPException(
                    status_code=400,
                    detail="This rental does not have a return request"
                )

            connection.execute(
                text("""
                    UPDATE rentals

                    SET
                        rental_status = 'Returned',
                        return_date = CURDATE()

                    WHERE rental_id = :rental_id
                """),
                {
                    "rental_id": rental_id
                }
            )

            connection.commit()

        return {
            "message": "Return confirmed successfully",
            "rental_id": rental_id
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to confirm return: {str(e)}"
        )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "running",
        "application": "DeviceRent"
    }


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
 # ============================================================
# CART PAGE
# ============================================================

@app.get("/cart.html")
def cart_page():
    return FileResponse(FRONTEND_DIR / "cart.html")


@app.get("/cart")
def cart_page_short():
    return FileResponse(FRONTEND_DIR / "cart.html")
# ============================================================
# CHECKOUT PAGE
# ============================================================

@app.get("/checkout.html")
def checkout_page():
    return FileResponse(FRONTEND_DIR / "checkout.html")


@app.get("/checkout")
def checkout_page_short():
    return FileResponse(FRONTEND_DIR / "checkout.html")

@app.get("/customer-login.html")
def customer_login_page():
    return FileResponse(FRONTEND_DIR / "customer-login.html")

@app.get("/seller-login.html")
def seller_login_page():
    return FileResponse(FRONTEND_DIR / "seller-login.html")