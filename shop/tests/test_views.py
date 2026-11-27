from django.test import TestCase, Client
from shop.models import Product

class ShopViewsTestCase(TestCase):

    def setUp(self):
        self.client = Client()

        self.product1 = Product.objects.create(
            name='Диван',
            price=45000
        )

        self.product2 = Product.objects.create(
            name='Кресло',
            price=18000
        )

    def test_webpage_accessibility(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_products_displayed(self):
        response = self.client.get('/')

        self.assertContains(response, 'Диван')
        self.assertContains(response, 'Кресло')

    def test_add_product_to_cart(self):
        response = self.client.get(
            f'/cart/add/{self.product1.id}/'
        )

        self.assertRedirects(response, '/')

        session = self.client.session
        self.assertIn(self.product1.id, session['cart'])

    def test_duplicate_product_not_added(self):
        self.client.get(f'/cart/add/{self.product1.id}/')
        self.client.get(f'/cart/add/{self.product1.id}/')

        cart = self.client.session['cart']

        self.assertEqual(cart.count(self.product1.id), 1)

    def test_cart_total_price(self):
        self.client.get(f'/cart/add/{self.product1.id}/')
        self.client.get(f'/cart/add/{self.product2.id}/')

        response = self.client.get('/cart/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_price'], 63000)

    def test_empty_cart(self):
        response = self.client.get('/cart/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ваша корзина пуста.')
        self.assertEqual(response.context['total_price'], 0)