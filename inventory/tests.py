from django.contrib.auth.models import User
from django.test import TestCase

from .models import Order, Product


class InventoryTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('boss', password='Str0ng-pass!')
        self.product = Product.objects.create(name='</script>', category='c', quantity=10, price=100, reorder_level=2)
        self.client.force_login(self.admin)

    def order(self, qty):
        self.client.post('/create-order/', {'product': self.product.pk, 'quantity': qty})
        self.product.refresh_from_db()

    def test_order_stock_and_price_history(self):
        self.order(4)
        self.assertEqual(self.product.quantity, 6)
        self.order(7)
        self.assertEqual(self.product.quantity, 6)
        self.product.price = 999
        self.product.save()
        self.assertEqual(Order.objects.get().total_price, 400)
        self.client.post(f'/delete/{self.product.pk}/')
        self.assertTrue(Product.objects.exists())
        self.client.post(f'/delete-order/{Order.objects.get().pk}/')
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_pages_and_permissions(self):
        self.order(1)
        for url in ('/admin-dashboard/', '/inventory/', '/orders/', '/reports/', '/create-order/', '/add/', '/signup/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get(f'/delete/{self.product.pk}/').status_code, 405)
        self.client.force_login(User.objects.create_user('u', password='x'))
        for url in ('/reports/', '/orders/', '/create-order/'):
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.assertRedirects(self.client.get('/'), '/user-dashboard/')
        self.assertEqual(self.client.get('/user-dashboard/').status_code, 200)

    def test_signup_cannot_self_promote(self):
        self.client.logout()
        self.client.post('/signup/', {'username': 'n', 'password1': 'Str0ng-pass!', 'password2': 'Str0ng-pass!', 'role': 'admin'})
        self.assertFalse(User.objects.get(username='n').is_superuser)
