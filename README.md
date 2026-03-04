# Address Book API

## Overview

This project is a minimal Address Book REST API built using FastAPI and SQLite.

The API allows users to:

* Create addresses
* Update addresses
* Delete addresses
* Retrieve all addresses
* Search addresses within a given radius using geographic coordinates

---

## Technologies Used

* Python 3
* FastAPI
* SQLAlchemy
* SQLite
* Uvicorn

---

## Installation & Setup

### 1. Clone the repository

git clone https://github.com/YOUR_USERNAME/address-book-api.git
cd address-book-api

### 2. Create a virtual environment

python -m venv venv

Activate:

Mac/Linux:
source venv/bin/activate

Windows:
venv\Scripts\activate

### 3. Install dependencies

pip install -r requirements.txt

### 4. Run the application

uvicorn app.main:app --reload

---

## API Documentation

After running the server, open:

http://127.0.0.1:8000/docs

FastAPI provides interactive Swagger documentation.

---

## Features

* Input validation using Pydantic
* SQLite database storage
* Distance calculation using Haversine formula
* Clean project structure (separation of concerns)
* Logging included

---

## Notes

* Coordinates are validated:

  * Latitude: -90 to 90
  * Longitude: -180 to 180
* Distance search uses Haversine formula (radius in kilometers)

---

