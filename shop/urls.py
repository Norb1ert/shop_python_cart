from django.urls import include, path

from . import views

app_name = "shop"

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("products/", views.product_list, name="product_list_all"),
    path("products/category/<slug:category_slug>/", views.product_list, name="product_list_by_category"),
    path("products/<slug:slug>/", views.product_detail, name="product_detail"),
    path("", include("shop.cart_urls")),
]