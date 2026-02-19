# utils/sms.py

from twilio.rest import Client
from django.conf import settings

from dotenv import load_dotenv

def send_violation_sms(user_phone, plate_number, amount):
    """
    Sends SMS notification when new violation is detected.
    """

    try:
        client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )

        message_body = (
            f"⚠️ ViScan Alert!\n"
            f"New violation detected.\n"
            f"Vehicle: {plate_number}\n"
            f"Fine: ₹{amount}\n"
            f"Please check your dashboard."
        )

        message = client.messages.create(
            body=message_body,
            from_=TWILIO_PHONE,
            to=user_phone  
        )

        print("SMS sent:", message.sid)
        return True

    except Exception as e:
        print("SMS Error:", e)
        return False
