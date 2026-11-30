from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from .validators import validate_avatar, validate_isbn

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to="avatars/", blank=True, validators=[validate_avatar])
    def __str__(self): return self.user.username

class Book(models.Model):
    AVAILABLE, RESERVED, BORROWED = "available", "reserved", "borrowed"
    STATUS_CHOICES = [(AVAILABLE, "Available"), (RESERVED, "Reserved"), (BORROWED, "Borrowed")]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField("ISBN", max_length=17, validators=[validate_isbn])
    edition = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(50)])
    copies = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(20)])
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=AVAILABLE)
    description = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]
    def __str__(self): return self.title
    def get_absolute_url(self): return reverse("book_detail", args=[self.pk])

class BorrowRequest(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="requests")
    requester = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField(max_length=500)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]
