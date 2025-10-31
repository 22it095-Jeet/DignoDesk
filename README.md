<h1 align="center">🧠 Dignodesk</h1>
<h3 align="center">A Smart Laboratory Management System</h3>

<p align="center">
A comprehensive web application built with <b>Django</b>, connecting patients directly with laboratories — simplifying everything from booking an appointment to understanding the final results.
</p>

---

## 🚀 Key Features

The platform is divided into three main modules, each with a dedicated dashboard and unique functionalities.

---

### 🧑‍⚕️ Patient Module

- 🔐 **Secure Authentication:** Email-based login and registration.  
- 🔍 **Lab Search:** Integrated search bar to find labs by name, city, or district.  
- 💬 **Modal Booking:** Seamless, single-page booking experience that loads lab tests in a pop-up modal.  
- 🏠 **At-Home Collection:** A separate workflow for scheduling home sample collections.  
- 📜 **Full History:** Dashboard to view appointment statuses (Pending, Approved, Rejected), invoices, and downloadable PDF reports.  
- ❌ **Appointment Cancellation:** Patients can cancel their own appointments anytime.

---

### 🔬 Laboratory Module

- 🧾 **Admin Verification:** Labs must be verified by an admin before accessing their dashboard.  
- 📊 **Analytics Dashboard:** Real-time cards displaying *Today's Revenue*, *Pending Samples*, and *Monthly Appointments*.  
- 📅 **Appointment Management:** Approve or reject both in-lab and at-home appointments (rejection requires a reason).  
- 🧪 **Test & Service Management:** Add tests from a master catalog, set custom prices, and remove offered services.  
- 📄 **Report Generation:** Interface to input results and generate a downloadable PDF report for the patient.

---

### ✨ Innovative Features

- 🤖 **AI-Powered Summaries:**  
  On-demand "Get Summary" button that uses the **Google Gemini API** to translate complex reports into easy-to-understand summaries.  

- 🧠 **Smart Scheduling:**  
  Provides helpful booking tips (e.g., *“Fasting Required”*).  

- ⭐ **Feedback System:**  
  Patients can leave ratings and feedback after appointment completion.

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
|:------|:------------------|
| **Backend** | Python, Django, Django REST Framework |
| **Database** | PostgreSQL |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Dynamic UI** | HTMX (for async interactions like loading tests and AI summaries) |
| **Styling** | Bootstrap 5 |
| **PDF Generation** | WeasyPrint |
| **AI Integration** | Google Gemini API |
| **Background Tasks** | Celery *(future enhancements like email reminders)* |

---

## 🏛️ System Architecture

The project follows the **Django MVT (Model-View-Template)** architecture.

- Uses a **CustomUser model** for role-based access (Admin, Laboratory, Patient).  
- A **normalized PostgreSQL database** manages relationships between users, appointments, reports, and feedback.

📘 *(You can insert your System Architecture diagram here.)*

---

## Installation & Setup

Follow these steps to set up the project locally 👇

### 1️: Clone the repository

```bash
git clone https://github.com/your-username/dignodesk.git
cd dignodesk
```
### 2: Create and activate a virtual environment
```bash
python -m venv myenv
source myenv/bin/activate  # On Windows: myenv\Scripts\activate
```

### 3: 📦 Install dependencies
```bash
pip install -r requirements.txt
```

### 4: 🗃️ Run database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5: 👤 Create a superuser (Admin)
```bash
python manage.py createsuperuser
```



### 6: 🚀 Run the development server
```bash
python manage.py runserver
```

---
##🧑‍💼 Access the Admin Panel

URL: http://127.0.0.1:8000/admin/
---

## 📸 Project Screenshots

### 🔐 Login Pages
<img width="1919" height="898" alt="Screenshot 2025-10-09 222814" src="https://github.com/user-attachments/assets/e7590cde-7ccc-4f4f-9d99-2882c40e0f05" />

<img width="1904" height="878" alt="Screenshot 2025-10-09 222912" src="https://github.com/user-attachments/assets/b15facc6-a7e5-49f7-a5ae-ce4aa6be2fa8" />

### 📊 Dashboard
<img width="1901" height="804" alt="Screenshot 2025-10-09 223129" src="https://github.com/user-attachments/assets/56013516-f667-466f-9e6c-72cc3765ab50" />
<img width="1893" height="911" alt="image" src="https://github.com/user-attachments/assets/23ced2e0-9102-41f4-9b29-f4d9548b173c" />






