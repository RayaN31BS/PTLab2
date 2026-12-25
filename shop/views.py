from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.generic.edit import CreateView

from .models import Product, Purchase

def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)

class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['person', 'address']

    def form_valid(self, form):
        form.instance.product = get_object_or_404(
            Product,
            id=self.kwargs['product_id']
        )

        self.object = form.save()

        return HttpResponse(
            f'Спасибо за покупку, {self.object.person}!'
        )
    
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', [])

    if product_id not in cart:
        cart.append(product_id)

    request.session['cart'] = cart

    return redirect('index')

def cart_view(request):
    cart = request.session.get('cart', [])

    products = Product.objects.filter(id__in=cart)
    total_price = sum(product.price for product in products)

    context = {
        'products': products,
        'total_price': total_price,
    }

    return render(request, 'shop/cart.html', context)



