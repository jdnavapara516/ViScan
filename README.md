# BRTS - Bus Rapid Transit System

A Django-based web application for managing vehicle violations using Automatic Number Plate Recognition (ANPR) technology.

## Features

- User registration and authentication
- Vehicle registration
- ANPR-based violation detection
- Wallet system for payments
- Admin dashboard for management
- SMS notifications via Twilio

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/brts.git
   cd brts
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv myenv
   myenv\Scripts\activate  # On Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the project root with the following variables:
   ```
   SECRET_KEY=your-secret-key-here
   TWILIO_ACCOUNT_SID=your-twilio-sid
   TWILIO_AUTH_TOKEN=your-twilio-token
   TWILIO_PHONE=your-twilio-phone-number
   ```

5. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (optional, for admin access):**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

8. **Access the application:**
   Open your browser and go to `http://127.0.0.1:8000/`

## Project Structure

- `brts/` - Django project settings
- `core/` - Main application
  - `anpr.py` - ANPR functionality
  - `models.py` - Database models
  - `views.py` - View functions
  - `templates/` - HTML templates
  - `static/` - Static files
  - `ml_models/` - Machine learning models
- `static/` - Project-level static files
- `templates/` - Project-level templates
- `temp/` - Temporary uploaded files (ignored)

## Technologies Used

- Django 5.2
- Python 3.x
- SQLite (for development)
- OpenCV and YOLO for ANPR
- Twilio for SMS
- Bootstrap for UI

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.