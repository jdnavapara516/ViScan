# ViScan - BRTS Violation Detection System 🚍

ViScan is a Django-based web application designed to detect BRTS lane violations using Automatic Number Plate Recognition (ANPR) powered by YOLO. The system captures vehicle number plates, detects violations, and notifies users via SMS.

---

## 🚀 Features

* User Registration & Login System
* Vehicle Registration
* ANPR-based Violation Detection using YOLOv11
* Wallet System for Fine Payments
* Admin Dashboard
* SMS Notifications via Twilio
* Automatic Number Plate Detection (YOLO v11 small)

---

## 🛠️ Tech Stack

* Django 5.2
* Python 3.x
* SQLite (Development Database)
* YOLOv11
* Twilio API
* Bootstrap

---

## 📂 Project Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/jdnavapara516/ViScan.git
cd ViScan
```

---

### 2. Create Virtual Environment

```bash
python -m venv myenv
myenv\Scripts\activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Environment Variables Setup

Create a `.env` file in the root directory and add:

```
SECRET_KEY=your-secret-key
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE=your_twilio_number
```

⚠️ Do not share your `.env` file publicly.

---

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

---

### 6. Create Admin User

```bash
python manage.py createsuperuser
```

---

### 7. Run the Server

```bash
python manage.py runserver
```

Visit:

```
http://127.0.0.1:8000/
```

---

## 🧠 ANPR Model Setup

Ensure your trained YOLO model file is placed inside:

```
core/ml_models/
```

Update the model path in:

```
core/anpr.py
```

---

## 📁 Project Structure

```
ViScan/
│
├── brts/
├── core/
│   ├── ml_models/
│   ├── templates/
│   ├── static/
│   ├── anpr.py
│   ├── models.py
│   └── views.py
│
├── static/
├── templates/
├── .env (ignored)
└── manage.py
```

---

## 📩 SMS Integration

SMS notifications are sent using Twilio API when a violation is detected.

---

## 📜 License

This project is licensed under the MIT License.

---

Now:

```bash
git add README.md
git commit -m "Updated README"
git push
```
