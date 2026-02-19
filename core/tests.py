from django.test import TestCase, Client
from django.contrib.auth.models import User
from unittest.mock import patch, MagicMock
from django.urls import reverse
from .models import UserProfile
from .models import Vehicle, Violation
from decimal import Decimal


class PaymentVerifyTests(TestCase):
	def setUp(self):
		self.client = Client()
		self.user = User.objects.create_user(username="tester", password="pass")
		# Create profile
		UserProfile.objects.create(user=self.user, wallet_balance=Decimal('0.00'))

	@patch("core.views.razorpay.Client")
	def test_payment_verify_updates_wallet(self, mock_razor_client):
		# Setup mock client
		instance = mock_razor_client.return_value
		instance.utility.verify_payment_signature.return_value = None
		instance.order.fetch.return_value = {"amount": 15000}

		self.client.login(username="tester", password="pass")

		payload = {
			"razorpay_payment_id": "pay_123",
			"razorpay_order_id": "order_123",
			"razorpay_signature": "sig_abc"
		}

		response = self.client.post(
			reverse("payment_verify"),
			data=payload,
			content_type="application/json",
		)

		self.assertEqual(response.status_code, 200)
		data = response.json()
		self.assertIn("message", data)

		# wallet should increase by ₹150.00
		profile = UserProfile.objects.get(user=self.user)
		self.assertEqual(profile.wallet_balance, Decimal('150.00'))


class AddMoneyAuthErrorTests(TestCase):
	def setUp(self):
		self.client = Client()
		self.user = User.objects.create_user(username="tester2", password="pass")
		UserProfile.objects.create(user=self.user, wallet_balance=Decimal('0.00'))

	@patch("core.views.razorpay.Client")
	def test_add_money_handles_auth_error(self, mock_razor_client):
		# simulate authentication failure when creating orders
		instance = mock_razor_client.return_value
		import razorpay as _rz
		instance.order.create.side_effect = _rz.errors.BadRequestError("Authentication failed")

		self.client.login(username="tester2", password="pass")

		response = self.client.post(reverse('add_money'), {"amount": "150"})

		# should render the add_money template with an error context
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Payment gateway error")


class DetectViolationTests(TestCase):
	def setUp(self):
		self.client = Client()
		# create owner user + vehicle
		self.owner = User.objects.create_user(username="owner", password="pass")
		UserProfile.objects.create(user=self.owner, wallet_balance=Decimal('1000.00'))  # ₹1000
		self.vehicle = Vehicle.objects.create(user=self.owner, plate_number="ABC123")

	@patch("core.views.extract_plate")
	def test_detect_debits_wallet_when_sufficient(self, mock_extract):
		mock_extract.return_value = "ABC 123"

		resp = self.client.get(reverse('detect_violation') + '?img=/tmp/x.jpg')
		self.assertEqual(resp.status_code, 200)
		data = resp.json()
		self.assertIn('wallet debited', data.get('message', '').lower())

		profile = UserProfile.objects.get(user=self.owner)
		self.assertEqual(profile.wallet_balance, Decimal('500.00'))

		# violation created and marked paid
		v = Violation.objects.filter(vehicle=self.vehicle).first()
		self.assertIsNotNone(v)
		self.assertEqual(v.status, 'paid')

	@patch("core.views.extract_plate")
	def test_detect_keeps_pending_when_insufficient(self, mock_extract):
		# give smaller balance
		prof = UserProfile.objects.get(user=self.owner)
		prof.wallet_balance = Decimal('5.00')
		prof.save()

		mock_extract.return_value = "ABC 123"

		resp = self.client.get(reverse('detect_violation') + '?img=/tmp/x.jpg')
		self.assertEqual(resp.status_code, 200)
		data = resp.json()
		self.assertIn('insufficient', data.get('message', '').lower())

		profile = UserProfile.objects.get(user=self.owner)
		self.assertEqual(profile.wallet_balance, Decimal('5.00'))

		v = Violation.objects.filter(vehicle=self.vehicle).first()
		self.assertIsNotNone(v)
		self.assertEqual(v.status, 'pending')
