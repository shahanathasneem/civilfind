from django.contrib import admin
from .models import Material, Category, Order

admin.site.register(Material)
admin.site.register(Category)
admin.site.register(Order)