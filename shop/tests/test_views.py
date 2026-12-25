
from django.test import TestCase, Client
from shop.models import Product, Purchase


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

    # Главная страница

    def test_webpage_accessibility(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_products_displayed(self):
        response = self.client.get('/')

        self.assertContains(response, 'Диван')
        self.assertContains(response, 'Кресло')

    # Добавление товаров в корзину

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

    def test_add_nonexistent_product(self):
        response = self.client.get('/cart/add/9999/')

        self.assertEqual(response.status_code, 404)

    # Просмотр корзины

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

    def test_cart_total_price_one_product(self):
        self.client.get(f'/cart/add/{self.product1.id}/')

        response = self.client.get('/cart/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_price'], 45000)

    def test_cart_persists_after_page_navigation(self):
        self.client.get(f'/cart/add/{self.product1.id}/')
        self.client.get('/')

        response = self.client.get('/cart/')

        self.assertContains(response, 'Диван')
        self.assertEqual(response.context['total_price'], 45000)

    def test_deleted_product_not_in_cart(self):
        self.client.get(f'/cart/add/{self.product1.id}/')
        self.product1.delete()

        response = self.client.get('/cart/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_price'], 0)
        self.assertEqual(response.context['products'].count(), 0)

    # Создание покупки

    def test_purchase_creation(self):
        response = self.client.post(
            f'/buy/{self.product1.id}/',
            {
                'person': 'Иванов',
                'address': 'Москва'
            }
        )

        self.assertEqual(response.status_code, 200)

    def test_purchase_saves_correct_product(self):
        self.client.post(
            f'/buy/{self.product1.id}/',
            {
                'person': 'Иванов',
                'address': 'Москва'
            }
        )

        self.assertTrue(
            Purchase.objects.filter(
                person='Иванов',
                address='Москва'
            ).exists()
        )

    def test_purchase_requires_person_and_address(self):
        response = self.client.post(
            f'/buy/{self.product1.id}/',
            {}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Purchase.objects.count(), 0)
