from django.db import models
from django.conf import settings
from materials.models import Order

class Payment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)

    amount = models.FloatField()

    payment_method = models.CharField(max_length=50)
    payment_status = models.CharField(max_length=20, default="Success")
    razorpay_payment_id = models.CharField(max_length=200, null=True, blank=True)
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username