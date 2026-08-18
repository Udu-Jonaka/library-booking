from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta

from .models import Booking
from inventory.models import Book


@login_required
def my_bookings(request):
    """User dashboard showing current and past bookings."""
    customer = request.user.customer
    active_bookings = Booking.objects.filter(customer=customer, status='BORROWED')
    past_bookings = Booking.objects.filter(customer=customer, status='RETURNED')

    # Mark overdue bookings
    today = timezone.now().date()
    for booking in active_bookings:
        if booking.due_date < today and booking.status == 'BORROWED':
            booking.status = 'OVERDUE'
            booking.save()

    # Re-fetch after potential status updates
    active_bookings = Booking.objects.filter(customer=customer, status__in=['BORROWED', 'OVERDUE'])

    context = {
        'active_bookings': active_bookings,
        'past_bookings': past_bookings,
        'active_count': active_bookings.count(),
        'total_read': past_bookings.count(),
        'overdue_count': active_bookings.filter(status='OVERDUE').count(),
    }
    return render(request, 'my_bookings.html', context)


@login_required
def borrow_book(request, book_id):
    """POST action to borrow a book."""
    if request.method != 'POST':
        return redirect('book_detail', book_id=book_id)

    book = get_object_or_404(Book, id=book_id, is_active=True)
    customer = request.user.customer

    # Check if user already has this book
    already_borrowed = Booking.objects.filter(
        customer=customer, book=book, status__in=['BORROWED', 'OVERDUE']
    ).exists()

    if already_borrowed:
        messages.warning(request, f'You already have "{book.title}" checked out.')
        return redirect('book_detail', book_id=book_id)

    if book.copies_available <= 0:
        messages.error(request, f'Sorry, "{book.title}" is currently out of stock.')
        return redirect('book_detail', book_id=book_id)

    start_date_str = request.POST.get('start_date')
    end_date_str = request.POST.get('end_date')

    if not start_date_str or not end_date_str:
        messages.error(request, 'Please provide both a start date and a return date.')
        return redirect('book_detail', book_id=book_id)

    try:
        from datetime import datetime
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        due_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError:
        messages.error(request, 'Invalid date format.')
        return redirect('book_detail', book_id=book_id)

    today = timezone.now().date()
    if start_date < today:
        messages.error(request, 'Start date cannot be in the past.')
        return redirect('book_detail', book_id=book_id)

    if due_date <= start_date:
        messages.error(request, 'Return date must be after the start date.')
        return redirect('book_detail', book_id=book_id)

    if (due_date - start_date).days > 14:
        messages.error(request, 'You cannot schedule a book for more than 14 days.')
        return redirect('book_detail', book_id=book_id)

    # Create booking and decrement stock
    Booking.objects.create(
        customer=customer,
        book=book,
        start_date=start_date,
        due_date=due_date,
        status='BORROWED',
    )
    book.copies_available -= 1
    book.save()

    messages.success(request, f'You\'ve borrowed "{book.title}" from {start_date.strftime("%b %d, %Y")} to {due_date.strftime("%b %d, %Y")}.')
    return redirect('my_bookings')


@login_required
def return_book(request, booking_id):
    """POST action to return a borrowed book."""
    if request.method != 'POST':
        return redirect('my_bookings')

    booking = get_object_or_404(
        Booking, id=booking_id, customer=request.user.customer,
        status__in=['BORROWED', 'OVERDUE']
    )

    booking.status = 'RETURNED'
    booking.returned_date = timezone.now().date()
    booking.save()

    booking.book.copies_available += 1
    booking.book.save()

    messages.success(request, f'You\'ve returned "{booking.book.title}". Thanks!')
    return redirect('my_bookings')
