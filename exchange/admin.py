from django.contrib import admin
from .models import Book, BorrowRequest, Profile
admin.site.register([Book, BorrowRequest, Profile])
