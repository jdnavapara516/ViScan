# 🚍 ViScan – BRTS Violation Detection System using ANPR

ViScan is an AI-powered web-based violation detection system developed to monitor unauthorized vehicle entry into BRTS lanes using Automatic Number Plate Recognition (ANPR).

The system detects vehicle number plates using a trained YOLOv11 deep learning model and extracts the vehicle registration number using the Gemini API. Once a violation is identified, the vehicle owner is notified via SMS and the fine amount is deducted from their in-app wallet.

---

## 🎯 Objective

To automate the process of detecting BRTS lane violations using computer vision and provide a smart digital system for violation tracking and fine management.

---

## 🚀 Features

* 🔐 User Registration and Authentication
* 🚗 Vehicle Registration System
* 📷 Number Plate Detection using YOLOv11
* 🔎 Number Plate Text Extraction using Gemini API
* 💰 Digital Wallet System for Fine Payment
* 📩 SMS Notification via Twilio
* 🛠️ Admin Dashboard for Violation Management
* 📊 Violation History Tracking

---

## 🧠 ANPR Processing Pipeline

The Automatic Number Plate Recognition (ANPR) system in ViScan works in two stages:

1. **Number Plate Detection**
   The YOLOv11 deep learning model is used to detect and localize the vehicle number plate from captured images.

2. **Text Extraction (OCR)**
   The detected number plate region is passed to the Gemini API, which extracts the alphanumeric vehicle registration number from the image.

This hybrid approach improves detection accuracy and enables efficient violation identification.

---

## 🧰 Tech Stack

| Technology           | Usage                                |
| -------------------- | ------------------------------------ |
| Django 5.2           | Backend Framework                    |
| Python               | Core Programming Language            |
| SQLite               | Development Database                 |
| OpenCV               | Image Processing                     |
| YOLOv11              | Number Plate Detection               |
| Gemini API           | OCR for Number Plate Text Extraction |
| Twilio API           | SMS Notifications                    |
| HTML, CSS, Bootstrap | Frontend UI                          |

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/jdnavapara516/ViScan.git
cd ViScan
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv myenv
myenv\Scripts\activate
```

---

### 3️⃣ Install Required Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Set Up Environment Variables

Create a `.env` file in the root directory and add the following:

```
SECRET_KEY=your-secret-key
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE=your-twilio-phone-number
GEMINI_API_KEY=your-gemini-api-key
```

⚠️ Make sure `.env` is added to `.gitignore`.

---

### 5️⃣ Apply Database Migrations

```bash
python manage.py migrate
```

---

### 6️⃣ Create Admin Account

```bash
python manage.py createsuperuser
```

---

### 7️⃣ Run the Server

```bash
python manage.py runserver
```

Open your browser and go to:

```
http://127.0.0.1:8000/
```

---

## 🧠 Model Configuration

Place your trained YOLOv11 model file inside:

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
├── brts/               # Project Settings
├── core/               # Main Application
│   ├── ml_models/      # YOLO Model Files
│   ├── templates/
│   ├── static/
│   ├── anpr.py
│   ├── models.py
│   └── views.py
│
├── static/
├── templates/
├── manage.py
└── .env (ignored)
```

---

## 📩 SMS Integration

Twilio API is used to notify vehicle owners via SMS when a violation is detected.

---

## 📌 Future Enhancements

* Real-time CCTV integration
* Cloud-based deployment
* Payment Gateway Integration
* AI-based Traffic Analytics

---
