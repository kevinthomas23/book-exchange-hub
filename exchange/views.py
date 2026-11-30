from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BookForm, ProfileForm, RequestForm, SignupForm
from .models import Book, Profile

def catalog(request):
    books = Book.objects.select_related("owner")
    q = request.GET.get("q", "").strip()
    if q:
        books = books.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(isbn__icontains=q))
    paginator = Paginator(books, 6)
    # get_page() safely handles non-integer and out-of-range numbers
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "catalog.html", {"page": page, "q": q})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = RequestForm()
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = RequestForm(request.POST)
        if book.owner == request.user:
            messages.error(request, "You cannot borrow your own book.")
        elif book.status != Book.AVAILABLE:
            messages.error(request, "This book is not available right now.")
        elif form.is_valid():
            r = form.save(commit=False)
            r.book, r.requester = book, request.user
            r.save()
            messages.success(request, "Request sent to the owner.")
            return redirect(book)
    reqs = book.requests.select_related("requester") if request.user == book.owner else []
    return render(request, "detail.html", {"book": book, "form": form, "reqs": reqs})

@login_required
def book_create(request):
    form = BookForm(request.POST or None)
    if form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, "Book listed.")
        return redirect(book)
    return render(request, "book_form.html", {"form": form, "heading": "List a Book"})

@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)  # non-owners get 404
    form = BookForm(request.POST or None, instance=book)
    if form.is_valid():
        form.save()
        messages.success(request, "Listing updated.")
        return redirect(book)
    return render(request, "book_form.html", {"form": form, "heading": "Edit Listing"})

@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Listing deleted.")
        return redirect("catalog")
    return render(request, "confirm_delete.html", {"book": book})

def signup(request):
    form = SignupForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("catalog")
    return render(request, "registration/signup.html", {"form": form})

@login_required
def profile(request):
    prof, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=prof)
    if form.is_valid():
        form.save()
        messages.success(request, "Profile photo updated.")
        return redirect("profile")
    return render(request, "profile.html", {"form": form, "prof": prof,
                                            "books": request.user.books.all()})
