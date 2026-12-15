-- FurMula3 MySQL Database Schema
-- Compatible with XAMPP / MySQL / MariaDB

CREATE DATABASE IF NOT EXISTS FurMula3;
USE FurMula3;

-- 1. Users
CREATE TABLE IF NOT EXISTS Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(30) DEFAULT '',
    user_type VARCHAR(50) DEFAULT 'General',
    address TEXT
);

-- 2. Breeds
CREATE TABLE IF NOT EXISTS Breeds (
    breed_id INT AUTO_INCREMENT PRIMARY KEY,
    breed_name VARCHAR(100) NOT NULL,
    species VARCHAR(50) NOT NULL
);

-- 3. Pets
CREATE TABLE IF NOT EXISTS Pets (
    pet_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT DEFAULT 0,
    gender VARCHAR(20),
    status VARCHAR(50) DEFAULT 'Available',
    breed_id INT,
    FOREIGN KEY (breed_id) REFERENCES Breeds(breed_id) ON DELETE SET NULL
);

-- 4. Adoptions
CREATE TABLE IF NOT EXISTS Adoptions (
    adoption_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    pet_id INT NOT NULL,
    adoption_date DATE,
    application_status VARCHAR(50) DEFAULT 'Pending',
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES Pets(pet_id) ON DELETE CASCADE
);

-- 5. Vets & Doctors
CREATE TABLE IF NOT EXISTS Vets_Doctors (
    vet_id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100) DEFAULT '',
    phone VARCHAR(30) DEFAULT '',
    clinic_address TEXT
);

-- 6. Appointments
CREATE TABLE IF NOT EXISTS Appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    vet_id INT NOT NULL,
    appointment_date DATETIME,
    reason TEXT,
    FOREIGN KEY (pet_id) REFERENCES Pets(pet_id) ON DELETE CASCADE,
    FOREIGN KEY (vet_id) REFERENCES Vets_Doctors(vet_id) ON DELETE CASCADE
);

-- 7. Medical Records
CREATE TABLE IF NOT EXISTS Medical_Records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    diagnosis TEXT,
    treatment_date DATE,
    vaccine_given VARCHAR(150) DEFAULT '',
    FOREIGN KEY (pet_id) REFERENCES Pets(pet_id) ON DELETE CASCADE
);

-- 8. Product Categories
CREATE TABLE IF NOT EXISTS Product_Categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

-- 9. Pet Products
CREATE TABLE IF NOT EXISTS Pet_Products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    category_id INT,
    FOREIGN KEY (category_id) REFERENCES Product_Categories(category_id) ON DELETE SET NULL
);

-- 10. Orders
CREATE TABLE IF NOT EXISTS Orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    order_date DATETIME,
    total_amount DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- 10b. Order Items (referenced by order creation flow)
CREATE TABLE IF NOT EXISTS Order_Items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES Pet_Products(product_id) ON DELETE CASCADE
);

-- 11. Donations
CREATE TABLE IF NOT EXISTS Donations (
    donation_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    donation_date DATE,
    payment_method VARCHAR(50) DEFAULT 'bKash',
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);
