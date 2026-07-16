from django.urls import path
from .views import make_payment, payment_success, razorpay_checkout

urlpatterns = [
    path(
    'fake-payment/<int:id>/',
    make_payment,
    name='fake_payment'
),
path(
'success/<int:id>/',
payment_success,
name='payment_success'
),
path(
'razorpay/<int:id>/',
razorpay_checkout,
name='razorpay_checkout'
)
]