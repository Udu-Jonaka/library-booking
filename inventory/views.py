from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Count, Sum
from .models import Book, GENRE_CHOICES


def homepage(request):
    """Landing page with featured books and platform stats."""
    featured_books = Book.objects.filter(is_active=True)[:6]
    total_books = Book.objects.filter(is_active=True).count()

    # Import here to avoid circular imports
    from bookings.models import Booking
    from users.models import Customer

    total_borrowed = Booking.objects.filter(status='BORROWED').count()
    total_members = Customer.objects.count()

    context = {
        'featured_books': featured_books,
        'total_books': total_books,
        'total_borrowed': total_borrowed,
        'total_members': total_members,
        'genres': GENRE_CHOICES,
    }
    return render(request, 'home.html', context)


def catalogue(request):
    """Browse all books with search and genre filtering."""
    books = Book.objects.filter(is_active=True)

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query)
        )

    # Genre filter
    genre = request.GET.get('genre', '').strip()
    if genre:
        books = books.filter(genre=genre)

    context = {
        'books': books,
        'genres': GENRE_CHOICES,
        'current_query': query,
        'current_genre': genre,
        'total_results': books.count(),
    }
    return render(request, 'catalogue.html', context)


def book_detail(request, book_id):
    """Single book page with borrow action."""
    book = get_object_or_404(Book, id=book_id, is_active=True)

    # Check if the current user already has this book borrowed
    user_has_borrowed = False
    if request.user.is_authenticated and hasattr(request.user, 'customer'):
        user_has_borrowed = book.bookings.filter(
            customer=request.user.customer,
            status='BORROWED'
        ).exists()

    context = {
        'book': book,
        'user_has_borrowed': user_has_borrowed,
    }
    return render(request, 'book_detail.html', context)