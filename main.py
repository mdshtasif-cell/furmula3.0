from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# FastAPI অ্যাপ অবজেক্ট তৈরি (Swagger UI ও OpenAPI অটোমেটিক ডক্স বন্ধ রাখা হয়েছে)
app = FastAPI(title="FurMula3 API", openapi_url=None, docs_url=None)


# ==========================================
# ১. CORS Middleware কনফিগারেশন
# ==========================================
# অন্যান্য ডোমেন/পোর্ট (যেমন Streamlit) থেকে ব্যাকএন্ডে API রিকোয়েস্ট আসার অনুমতি দেওয়া
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # সকল অরিজিন অনুমোদন
    allow_credentials=True,
    allow_methods=["*"],      # GET, POST, DELETE ইত্যাদি সব মেথড অনুমোদন
    allow_headers=["*"],      # সকল হেডার অনুমোদন
)


# ==========================================
# ২. MySQL ডাটাবেজ কানেকশন ফাংশন
# ==========================================
_schema_initialized = False

TENANT_TABLES = [
    "Users", "Breeds", "Pets", "Adoptions", "Vets", "Appointments",
    "Medical_Records", "Product_Categories", "Pet_Products", "Orders",
    "Order_Items", "Donations"
]


def ensure_multi_tenant_schema(conn):
    global _schema_initialized
    if _schema_initialized:
        return
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portal_accounts (
            account_id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute(
        "INSERT IGNORE INTO portal_accounts (username, password) VALUES (%s, %s)",
        ("admin", "admin123"),
    )
    for tbl in TENANT_TABLES:
        try:
            cursor.execute(f"ALTER TABLE {tbl} ADD COLUMN owner_username VARCHAR(100) NOT NULL DEFAULT 'admin'")
        except Exception:
            pass
    conn.commit()
    cursor.close()
    _schema_initialized = True


def get_db_connection():
    # MySQL ডাটাবেজের সাথে কানেকশন তৈরি ও রিটার্ন (env ভ্যারিয়েবল না থাকলে লোকাল ডিফল্ট ব্যবহার হবে)
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "FurMula3")
    )
    ensure_multi_tenant_schema(conn)
    return conn


@app.post("/api/auth/register")
def register_account(data: dict):
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    if not username or not password:
        return {"success": False, "error": "Username and password are required"}
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT account_id FROM portal_accounts WHERE username = %s", (username,))
        if cursor.fetchone():
            return {"success": False, "error": "Username already exists"}
        cursor.execute("INSERT INTO portal_accounts (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        return {"success": True, "username": username}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


@app.post("/api/auth/login")
def login_account(data: dict):
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT username FROM portal_accounts WHERE username = %s AND password = %s",
            (username, password),
        )
        row = cursor.fetchone()
        if row:
            return {"success": True, "username": row["username"]}
        return {"success": False, "error": "Invalid username or password"}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


# ==========================================
# ----------------- API Endpoints -----------------
# ==========================================

# হেলথ চেক রোড বা হোম অ্যান্ডপয়েন্ট (সার্ভার রানিং আছে কিনা চেক করার জন্য)
@app.get("/")
def home():
    return {"status": "Success", "message": "FurMula3 Backend is Running Successfully!"}


# ==========================================
# --- ১. USERS APIs (ইউজার তথ্য হ্যান্ডলিং) ---
# ==========================================

# সকল ইউজার ডাটা রিড করা
@app.get("/api/users")
def get_users(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True) # dictionary=True দিলে রেজাল্ট JSON ফরম্যাটে আসে
        cursor.execute("SELECT * FROM Users WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন ইউজার যোগ করা
@app.post("/api/users")
def add_user(user: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        query = "INSERT INTO Users (name, email, phone, user_type, address, owner_username) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (user.get("name"), user.get("email"), user.get("phone", ""), user.get("user_type", "General"), user.get("address", ""), x_owner_user))
        db.commit() # ডাটাবেজে পরিবর্তন সেভ করা
        cursor.close()
        db.close()
        return {"success": True, "message": "User created successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ইউজার মুছে ফেলা
@app.delete("/api/users/{user_id}")
def delete_user(user_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Users WHERE user_id = %s", (user_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"User {user_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ২. BREEDS API (পোষা প্রাণীর ব্রিড তথ্য) ---
# ==========================================

# সকল ব্রিডের তালিকা পড়া
@app.get("/api/breeds")
def get_breeds(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Breeds WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন ব্রিড যোগ করা
@app.post("/api/breeds")
def add_breed(breed: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        query = "INSERT INTO Breeds (breed_name, species, owner_username) VALUES (%s, %s, %s)"
        cursor.execute(query, (breed.get("breed_name"), breed.get("species"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Breed added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ব্রিড ডাটা মুছে ফেলা
@app.delete("/api/breeds/{breed_id}")
def delete_breed(breed_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Breeds WHERE breed_id = %s", (breed_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Breed {breed_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৩. PETS APIs (পোষা প্রাণীর মূল তথ্য) ---
# ==========================================

# সকল পেটের তালিকা পড়া
@app.get("/api/pets")
def get_pets(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Pets WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন পেট যোগ করা
@app.post("/api/pets")
def add_pet(pet: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        query = "INSERT INTO Pets (name, age, gender, status, breed_id, owner_username) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (pet.get("name"), pet.get("age"), pet.get("gender"), pet.get("status", "Available"), pet.get("breed_id"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Pet added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# পেট ডাটা মুছে ফেলা
@app.delete("/api/pets/{pet_id}")
def delete_pet(pet_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Pets WHERE pet_id = %s", (pet_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Pet {pet_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৪. ADOPTIONS APIs (অ্যাডাপশন রেকর্ড) ---
# ==========================================

# সকল অ্যাডাপশন ডাটা পড়া
@app.get("/api/adoptions")
def get_adoptions(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Adoptions WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন অ্যাডাপশন রেকর্ড তৈরি
@app.post("/api/adoptions")
def add_adoption(adoption: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        # ফ্রন্টএন্ড থেকে তারিখ না আসলে আজকের তারিখ স্বয়ংক্রিয়ভাবে বসানো
        adoption_date = adoption.get("adoption_date") or datetime.now().strftime('%Y-%m-%d')
        
        query = "INSERT INTO Adoptions (user_id, pet_id, adoption_date, application_status, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (adoption.get("user_id"), adoption.get("pet_id"), adoption_date, adoption.get("application_status", "Pending"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Adoption record created successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# অ্যাডাপশন রেকর্ড মুছে ফেলা
@app.delete("/api/adoptions/{adoption_id}")
def delete_adoption(adoption_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Adoptions WHERE adoption_id = %s", (adoption_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Adoption record {adoption_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৫. VETS DOCTORS API (ডাক্তারদের তথ্য) ---
# ==========================================

# সকল ডাক্তারের তালিকা পড়া
@app.get("/api/vets")
def get_vets(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Vets_Doctors WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন ডাক্তার যোগ করা
@app.post("/api/vets")
def add_vet(vet: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        query = "INSERT INTO Vets_Doctors (doctor_name, specialization, phone, clinic_address, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (vet.get("doctor_name"), vet.get("specialization", ""), vet.get("phone", ""), vet.get("clinic_address", ""), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Vet added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ডাক্তার ডাটা মুছে ফেলা
@app.delete("/api/vets/{vet_id}")
def delete_vet(vet_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Vets_Doctors WHERE vet_id = %s", (vet_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Vet {vet_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৬. APPOINTMENTS API (ডাক্তারের অ্যাপয়েন্টমেন্ট) ---
# ==========================================

# সকল অ্যাপয়েন্টমেন্ট দেখা
@app.get("/api/appointments")
def get_appointments(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Appointments WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন অ্যাপয়েন্টমেন্ট সেড্যুল করা
@app.post("/api/appointments")
def add_appointment(appointment: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        # তারিখ ফাঁকা থাকলে বর্তমান তারিখ ও সময় সেট হবে
        appointment_date = appointment.get("appointment_date") or datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        query = "INSERT INTO Appointments (pet_id, vet_id, appointment_date, reason, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (appointment.get("pet_id"), appointment.get("vet_id"), appointment_date, appointment.get("reason", ""), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Appointment scheduled successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# অ্যাপয়েন্টমেন্ট মুছে ফেলা
@app.delete("/api/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Appointments WHERE appointment_id = %s", (appointment_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Appointment {appointment_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৭. MEDICAL RECORDS API (চিকিৎসা সংক্রান্ত রেকর্ড) ---
# ==========================================

# সকল মেডিকেল রেকর্ড পড়া
@app.get("/api/medical-records")
def get_medical_records(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Medical_Records WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন মেডিকেল রেকর্ড যুক্ত করা
@app.post("/api/medical-records")
def add_medical_record(record: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        treatment_date = record.get("treatment_date") or datetime.now().strftime('%Y-%m-%d')
        
        query = "INSERT INTO Medical_Records (pet_id, diagnosis, treatment_date, vaccine_given, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (record.get("pet_id"), record.get("diagnosis", ""), treatment_date, record.get("vaccine_given", ""), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Medical record added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# মেডিকেল রেকর্ড ডাটা মুছে ফেলা
@app.delete("/api/medical-records/{record_id}")
def delete_medical_record(record_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Medical_Records WHERE record_id = %s", (record_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Medical record {record_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৮. PRODUCT CATEGORIES API (পণ্যের ক্যাটাগরি) ---
# ==========================================

# সকল ক্যাটাগরি পড়া
@app.get("/api/categories")
def get_categories(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Product_Categories WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন ক্যাটাগরি যোগ করা
@app.post("/api/categories")
def add_category(category: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        query = "INSERT INTO Product_Categories (category_name, owner_username) VALUES (%s, %s)"
        cursor.execute(query, (category.get("category_name"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Product category added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ক্যাটাগরি মুছে ফেলা
@app.delete("/api/categories/{category_id}")
def delete_category(category_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Product_Categories WHERE category_id = %s", (category_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Category {category_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ৯. PET PRODUCTS API (পোষা প্রাণীর পণ্য/প্রোডাক্ট) ---
# ==========================================

# সকল প্রোডাক্ট দেখতে পাওয়া
@app.get("/api/products")
def get_products(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Pet_Products WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন প্রোডাক্ট যোগ করা
@app.post("/api/products")
def add_product(product: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        # product_name অথবা name যে কোনো নামে ফিল্ড আসলেও তা হ্যান্ডেল করা
        product_name = product.get("product_name") or product.get("name")
        stock_quantity = product.get("stock_quantity") if product.get("stock_quantity") is not None else product.get("stock", 0)
        
        query = "INSERT INTO Pet_Products (product_name, price, stock_quantity, category_id, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (product_name, product.get("price"), stock_quantity, product.get("category_id"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Product added successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# প্রোডাক্টের দাম ও স্টক আপডেট করা
@app.put("/api/products/{product_id}")
def update_product(product_id: int, product: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        fields = []
        values = []
        if product.get("product_name") is not None:
            fields.append("product_name = %s")
            values.append(product.get("product_name"))
        if product.get("price") is not None:
            fields.append("price = %s")
            values.append(product.get("price"))
        if product.get("stock_quantity") is not None:
            fields.append("stock_quantity = %s")
            values.append(product.get("stock_quantity"))
        if product.get("category_id") is not None:
            fields.append("category_id = %s")
            values.append(product.get("category_id"))

        if not fields:
            cursor.close()
            db.close()
            return {"success": False, "error": "No fields provided to update."}

        values.append(product_id)
        query = f"UPDATE Pet_Products SET {', '.join(fields)} WHERE product_id = %s"
        cursor.execute(query, tuple(values))
        db.commit()
        updated = cursor.rowcount
        cursor.close()
        db.close()
        if updated == 0:
            return {"success": False, "error": f"Product {product_id} not found."}
        return {"success": True, "message": f"Product {product_id} updated successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# প্রোডাক্ট ডিলিট করা
@app.delete("/api/products/{product_id}")
def delete_product(product_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Pet_Products WHERE product_id = %s", (product_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Product {product_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ১০. ORDERS API (অর্ডার ও অর্ডার আইটেম প্রসেসিং) ---
# ==========================================

# সকল অর্ডার পড়া
@app.get("/api/orders")
def get_orders(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Orders WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন অর্ডার এবং সাথে সাথে Order_Items সেভ ও স্টক কমানো
@app.post("/api/orders")
def add_order(order: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        order_date = order.get("order_date")
        if not order_date:
            order_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        product_id = order.get("product_id")
        quantity = int(order.get("quantity", 1) or 1)

        if product_id is not None:
            cursor.execute("SELECT stock_quantity FROM Pet_Products WHERE product_id = %s", (product_id,))
            prod = cursor.fetchone()
            if not prod:
                cursor.close()
                db.close()
                return {"success": False, "error": f"Product ID {product_id} not found."}
            if prod["stock_quantity"] < quantity:
                cursor.close()
                db.close()
                return {"success": False, "error": f"Insufficient stock! Available: {prod['stock_quantity']}"}

        query = "INSERT INTO Orders (user_id, order_date, total_amount, owner_username) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (order.get("user_id"), order_date, order.get("total_amount"), x_owner_user))
        order_id = cursor.lastrowid

        if product_id is not None:
            cursor.execute("INSERT INTO Order_Items (order_id, product_id, quantity, owner_username) VALUES (%s, %s, %s, %s)", (order_id, product_id, quantity, x_owner_user))
            cursor.execute(
                "UPDATE Pet_Products SET stock_quantity = stock_quantity - %s WHERE product_id = %s",
                (quantity, product_id)
            )

        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Order created and stock updated successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# অর্ডার ডাটা মুছে ফেলা
@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Orders WHERE order_id = %s", (order_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Order {order_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ১০ক. ORDER ITEMS API (অর্ডার আইটেম) ---
# ==========================================

# সকল অর্ডার আইটেম পড়া
@app.get("/api/order-items")
def get_order_items(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Order_Items WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}


# অর্ডার আইটেম মুছে ফেলা
@app.delete("/api/order-items/{order_item_id}")
def delete_order_item(order_item_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Order_Items WHERE order_item_id = %s", (order_item_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Order item {order_item_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ==========================================
# --- ১১. DONATIONS API (অনুদান তথ্য) ---
# ==========================================

# সকল ডোনেশন রেকর্ড পড়া
@app.get("/api/donations")
def get_donations(x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Donations WHERE owner_username = %s", (x_owner_user,))
        data = cursor.fetchall()
        cursor.close()
        db.close()
        return {"success": True, "data": data}
    except Exception as e:
        return {"success": False, "error": str(e)}

# নতুন অনুদান রেকর্ড সংরক্ষণ করা
@app.post("/api/donations")
def add_donation(donation: dict, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        donation_date = donation.get("donation_date") or datetime.now().strftime('%Y-%m-%d')
        
        query = "INSERT INTO Donations (user_id, amount, donation_date, payment_method, owner_username) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (donation.get("user_id"), donation.get("amount"), donation_date, donation.get("payment_method", "bKash"), x_owner_user))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": "Donation recorded successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ডোনেশন রেকর্ড মুছে ফেলা
@app.delete("/api/donations/{donation_id}")
def delete_donation(donation_id: int, x_owner_user: str = Header(default="admin")):
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("DELETE FROM Donations WHERE donation_id = %s", (donation_id,))
        db.commit()
        cursor.close()
        db.close()
        return {"success": True, "message": f"Donation {donation_id} deleted successfully!"}
    except Exception as e:
        return {"success": False, "error": str(e)}