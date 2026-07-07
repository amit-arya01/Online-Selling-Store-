from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('product/', views.productPage, name='product'),
    path('register/', views.register, name='register'),
    path('login/', views.signin, name='login'),
    path('ownerdashboard/', views.ownerdashboard, name='ownerdashboard'),
    path('ownerlogin/', views.ownersignin, name='ownerlogin'),
    path('vieworders/', views.vieworders, name='vieworders'),
    path('logout/', views.signout, name='logout'),
    path('user/', views.user, name='user'),
    path('changepass/', views.changepass, name='changepass'),
    path('orders/', views.orders, name='orders'),
    path('buynow/', views.buynow, name='buynow'),
    path('checkout/', views.checkout, name='checkout'),
    path('changepass/', views.changepass, name='changepass'),
    path('mycart/', views.mycart, name='mycart'),
    path('update_cart/', views.update_cart, name='update_cart'),
    path('search/', views.search_results, name='search_results'),
    path('owner_products/', views.owner_products, name='owner_products'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add_product/', views.add_product, name='add_product'),
    path('edit_product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete_product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('owner_customers/', views.owner_customers, name='owner_customers'),
    
]