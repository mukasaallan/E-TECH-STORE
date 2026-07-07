from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='etechapp/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path(
        'password-change/',
        auth_views.PasswordChangeView.as_view(
            template_name='etechapp/password_change.html',
            success_url=reverse_lazy('password_change_done')
        ),
        name='password_change',
    ),
    path(
        'password-change/done/',
        auth_views.PasswordChangeDoneView.as_view(template_name='etechapp/password_change_done.html'),
        name='password_change_done',
    ),
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/add/', views.supplier_create, name='supplier_create'),
    path('suppliers/<int:pk>/', views.supplier_detail, name='supplier_detail'),
    path('suppliers/<int:pk>/edit/', views.supplier_edit, name='supplier_edit'),
    path('suppliers/<int:pk>/delete/', views.supplier_delete, name='supplier_delete'),
    path('stock/add/', views.stock_add, name='stock_add'),
    path('stock/remove/', views.stock_remove, name='stock_remove'),
    path('sales/', views.sale_list, name='sale_list'),
    path('sales/<int:pk>/cancel/', views.sale_cancel, name='sale_cancel'),
    path('sales/<int:pk>/receipt/', views.sale_receipt, name='sale_receipt'),
    path('reports/', views.reports, name='reports'),
]
