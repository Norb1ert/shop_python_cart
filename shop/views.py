from decimal import Decimal

from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Category, Product


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True)

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    return render(
        request,
        "shop/product_list.html",
        {
            "category": category,
            "categories": categories,
            "products": products,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "shop/product_detail.html", {"product": product})


def cart_detail(request):
    cart = request.session.get("cart", {})  # {"12": {"qty": 2}, ...}

    product_ids = [int(pid) for pid in cart.keys()] if cart else []
    products = Product.objects.filter(id__in=product_ids, is_active=True)

    items = []
    total = Decimal("0.00")

    for product in products:
        pid = str(product.id)
        qty = int(cart.get(pid, {}).get("qty", 0))
        if qty <= 0:
            continue

        line_total = product.price * qty
        total += line_total
        items.append({"product": product, "qty": qty, "line_total": line_total})

    return render(request, "shop/cart_detail.html", {"items": items, "total": total})


@require_POST
def cart_add(request, product_id: int):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    cart = request.session.get("cart", {})
    pid = str(product.id)
    cart[pid] = {"qty": int(cart.get(pid, {}).get("qty", 0)) + 1}

    request.session["cart"] = cart
    request.session.modified = True
    return redirect("shop:cart_detail")


@require_POST
def cart_remove(request, product_id: int):
    cart = request.session.get("cart", {})
    pid = str(product_id)

    if pid in cart:
        del cart[pid]
        request.session["cart"] = cart
        request.session.modified = True

    return redirect("shop:cart_detail")