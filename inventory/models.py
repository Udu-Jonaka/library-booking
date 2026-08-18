from django.db import models

GENRE_CHOICES = [
    ('fiction', 'Fiction'),
    ('non-fiction', 'Non-Fiction'),
    ('science', 'Science'),
    ('history', 'History'),
    ('technology', 'Technology'),
    ('fantasy', 'Fantasy'),
    ('romance', 'Romance'),
    ('mystery', 'Mystery'),
    ('biography', 'Biography'),
    ('self-help', 'Self-Help'),
    ('other', 'Other'),
]


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField(max_length=13, blank=True, default='')
    description = models.TextField(blank=True, default='')
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='fiction')
    copies_available = models.PositiveIntegerField(default=1)
    cover_image_url = models.URLField(blank=True, default='')
    date_added = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date_added']

    def __str__(self):
        return f"{self.title} by {self.author}"

    @property
    def is_available(self):
        return self.copies_available > 0