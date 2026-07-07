from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Product


class UserAccessTests(TestCase):
    def test_new_user_can_register_and_create_product(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newstaffuser',
                'email': 'newstaffuser@example.com',
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

        create_response = self.client.post(
            reverse('product_create'),
            {
                'name': 'New Product',
                'description': 'Created by a new user',
                'quantity': 10,
                'reorder_level': 2,
                'cost_price': '5.00',
                'sale_price': '7.50',
            },
        )

        self.assertEqual(create_response.status_code, 302)
        self.assertTrue(Product.objects.filter(name='New Product').exists())
