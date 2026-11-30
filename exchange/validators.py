import os, re
from django.core.exceptions import ValidationError

def validate_isbn(value):
    s = value.replace("-", "").replace(" ", "")
    if not re.fullmatch(r"\d{9}[\dXx]|\d{13}", s):
        raise ValidationError("Enter a valid ISBN-10 or ISBN-13 (hyphens allowed).")

def validate_avatar(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in (".jpg", ".jpeg", ".png"):
        raise ValidationError("Only .jpg, .jpeg or .png images are allowed.")
    if f.size > 2 * 1024 * 1024:
        raise ValidationError("Image must be 2 MB or smaller.")
