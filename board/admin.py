from django.contrib import admin
from .models import Message

# This makes the Thought Jar visible in your Django admin panel
admin.site.register(Message)