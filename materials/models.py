from django.db import models
from accounts.models import CustomUser

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Material(models.Model):
    supplier = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)

    name = models.CharField(max_length=100)
    price = models.FloatField()
    quantity = models.IntegerField()
    description = models.TextField()
    image = models.ImageField(upload_to='materials/', null=True, blank=True)

    def __str__(self):
        return self.name
    


# 🛒 CART
class Cart(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)


# 📦 ORDER
class Order(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField()

    total_price = models.FloatField()

    # supplier workflow
    status = models.CharField(
        max_length=30,
        default="Pending"
    )

    # payment workflow
    payment_status = models.CharField(
        max_length=30,
        default="Pending"
    )
    def __str__(self):
        return self.material.name

# ⭐ SUPPLIER RATING
class SupplierRating(models.Model):

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='given_ratings'
    )

    supplier = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='received_ratings'
    )

    rating = models.IntegerField()  # 1 to 5

    review = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['customer', 'supplier']


# ⭐ MATERIAL REVIEW
class MaterialReview(models.Model):

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.IntegerField(default=1)

    review = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = ['customer', 'material']

    def __str__(self):
        return f"{self.customer.username} - {self.material.name}"
    



class RestockNotification(models.Model):

    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = (
            'customer',
            'material'
        )
class Notification(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.message