from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculator

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_url = reverse('calculator')
    
    def test_get_endpoint(self):
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('result', response.data)

    def test_post_endpoint_add_positive_floats(self):
        data = {'operation': 'add', 'a': 12.34, 'b': 56.78}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 69.12)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 69.12)

    def test_post_endpoint_add_one_negative_float(self):
        data = {'operation': 'add', 'a': 10.5, 'b': -5.25}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.25)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 5.25)
    
    def test_post_endpoint_add_non_numeric_input(self):
        data = {'operation': 'add', 'a': 'abc', 'b': 12.34}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')
        calculator = Calculator.objects.first()
        if calculator:
            self.assertEqual(calculator.result,0.0) #Or whatever the initial value is.

    def test_post_endpoint_add_exceeding_maximum_value(self):
        data = {'operation': 'add', 'a': 1.7976931348623157E308, 'b': 1.7976931348623157E308}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculator = Calculator.objects.first()
        self.assertNotEqual(calculator.result, 1.7976931348623157E308 + 1.7976931348623157E308)

    def test_post_endpoint_subtract_valid(self):
        data = {'operation': 'subtract', 'a': 10.5, 'b': 5.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 5.3)

    def test_post_endpoint_subtract_negative(self):
        data = {'operation': 'subtract', 'a': 7.0, 'b': -3.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 10.0)
    
    def test_post_endpoint_subtract_invalid_input(self):
        data = {'operation': 'subtract', 'a': 'abc', 'b': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')
        calculator = Calculator.objects.first()
        if calculator:
            self.assertEqual(calculator.result, 0.0)

    def test_post_endpoint_subtract_exceeding_precision(self):
        data = {'operation': 'subtract', 'a': 10.123456789, 'b': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 5.123456789)

    def test_post_endpoint_multiply_positive(self):
        data = {'operation': 'multiply', 'a': 2.5, 'b': 4.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 10.0)

    def test_post_endpoint_multiply_negative(self):
        data = {'operation': 'multiply', 'a': -2.5, 'b': -4.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 10.0)
    
    def test_post_endpoint_multiply_nan(self):
        data = {'operation': 'multiply', 'a': 'NaN', 'b': 4.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')
        calculator = Calculator.objects.first()
        if calculator:
            self.assertEqual(calculator.result, 0.0)

    def test_post_endpoint_multiply_overflow(self):
        data = {'operation': 'multiply', 'a': 1.0e308, 'b': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculator = Calculator.objects.first()
        self.assertNotEqual(calculator.result, 1.0e308 * 2.0)

    def test_post_endpoint_divide_valid(self):
        data = {'operation': 'divide', 'a': 10.0, 'b': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 5.0)
    
    def test_post_endpoint_divide_negative(self):
        data = {'operation': 'divide', 'a': -10.0, 'b': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -5.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, -5.0)

    def test_post_endpoint_divide_by_zero(self):
        data = {'operation': 'divide', 'a': 10.0, 'b': 0.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Cannot divide by zero.')
        calculator = Calculator.objects.first()
        if calculator:
            self.assertEqual(calculator.result, 0.0)

    def test_post_endpoint_divide_invalid_input(self):
        data = {'operation': 'divide', 'a': 'abc', 'b': 2.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')
        calculator = Calculator.objects.first()
        if calculator:
            self.assertEqual(calculator.result, 0.0)

    def test_delete_endpoint(self):
        Calculator.objects.create(result=10.0)
        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        calculator = Calculator.objects.first()
        self.assertEqual(calculator.result, 0.0)

    def test_delete_endpoint_calculator_not_found(self):
        Calculator.objects.all().delete()
        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('message', response.data)
        self.assertEqual(response.data['message'], 'Calculator not found.')