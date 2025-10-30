Dignodesk: A Smart Laboratory Management System

Developed by: Jeet Patel (22IT095) & Neel Patel (22IT100)
Institution: Charotar University of Science and Technology, Changa
Framework: Django (Python)
Database: SQL Lite

📖 Overview

Dignodesk is a smart web-based laboratory management system designed to bridge the gap between patients and diagnostic laboratories.
It provides a user-friendly digital platform where patients can:

Book appointments online (in-lab or at-home sample collection)

Access medical reports and billing details

View AI-generated summaries of their medical reports

Laboratories benefit from a dedicated dashboard that simplifies managing appointments, test samples, and patient records, making diagnostics more efficient and accessible.

🎯Objectives

Enable patients to book and manage test appointments online

Allow labs to handle appointments, samples, and reports efficiently

Provide patients access to medical reports, history, and billing

Integrate AI-powered report summarization for easy understanding

Improve transparency and convenience in healthcare services

⚙️ System Architecture

The system has three key roles:

Admin:-	Verifies labs, manages master test list
Laboratory:-	Manages appointments, uploads test results, edits pricing
Patient:-	Books tests, downloads reports, views billing & report summaries

🔑 Core Modules

User Management & Authentication
Secure registration/login with role-based access and admin verification.

Laboratory Management
Dashboard for managing tests, pricing, appointments, and reports.

Patient & Appointment Management
Search labs, book appointments, view history, and download PDFs.

At-Home Sample Collection
Book home visits and manage home collection workflows.

Feedback Module
Collect patient feedback and ratings for labs to ensure quality service.

AI Integration
Utilizes Google Gemini API to generate patient-friendly medical report summaries.

🧠 Key Features

Online booking system (lab and home collection)
Secure role-based access (Admin, Lab, Patient)
Digital billing and PDF report downloads
AI-generated medical report summaries
Feedback system for continuous improvement
Real-time analytics for labs

🚀Advantages

Reduces manual work for laboratories
Provides transparency in billing and test status
Enhances accessibility for elderly and remote patients
Improves efficiency with automated workflows
Offers data-driven insights for labs through analytics

Installation & Setup
1️⃣ Clone the Repository
git clone https://github.com/yourusername/Dignodesk.git
cd Dignodesk

2️⃣ Create Virtual Environment
python -m venv venv
source venv/bin/activate    # For Linux/Mac
venv\Scripts\activate       # For Windows

3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Setup Database

Create a PostgreSQL database (e.g., dignodesk_db)

Update database settings in settings.py

5️⃣ Run Migrations
python manage.py makemigrations
python manage.py migrate

6️⃣ Run the Server
python manage.py runserver


Access the app at 👉 http://127.0.0.1:8000/

