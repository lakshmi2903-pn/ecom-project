from django.contrib import admin
from .models import Product, Category # Add Category here

admin.site.register(Product)
admin.site.register(Category) # Add this line
