from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('login', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('register/customer/', views.register_customer, name='register_customer'),
    path('register/supplier/', views.register_supplier, name='register_supplier'),

    path('customer/home/', views.customer_home, name='customer_home'),
    path('supplier/home/', views.supplier_home, name='supplier_home'),
    path('adm/home/', views.admin_home, name='admin_home'),

    path('approvals/', views.supplier_approvals, name='supplier_approvals'),
path('approve/<int:id>/', views.approve_supplier, name='approve_supplier'),
path('reject/<int:id>/', views.reject_supplier, name='reject_supplier'),
# urls.py

path('forgot-password/', views.forgot_password, name='forgot_password'),
path('verify-otp/', views.verify_otp, name='verify_otp'),
path('reset-password/', views.reset_password, name='reset_password'),
]