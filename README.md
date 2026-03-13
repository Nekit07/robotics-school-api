# Robotics School API 🤖

A fast and modern RESTful API built with **FastAPI** to manage students, courses, and hardware inventory for a programming and robotics school.

## Features
* **Student Management:** Register and track students (ages 6-15) enrolled in Python, C++, or Arduino courses.
* **Inventory Tracking:** Manage hardware kits (e.g., Arduino Uno, Sensor Packs).
* **Kit Assignment:** Safely assign available hardware kits to specific students and track their status.
* **Interactive Documentation:** Automatically generated Swagger UI for testing endpoints right from the browser.

## Tech Stack
* **Framework:** FastAPI
* **Database:** SQLite + SQLAlchemy (ORM)
* **Data Validation:** Pydantic

## Installation & Setup

1. Clone the repository and navigate to the project directory.
2. Install the required dependencies:
```bash
pip install -r requirements.txt
How to Run
Start the ASGI server using Uvicorn:

Bash
uvicorn main:app --reload
Once the server is running, open your browser and navigate to:
👉 http://127.0.0.1:8000/docs to view the interactive API documentation and test the endpoints.