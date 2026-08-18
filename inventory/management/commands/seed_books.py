"""
Management command to seed the database with books from the Open Library API.
Usage: python manage.py seed_books
"""
import json
import random
import urllib.request
import urllib.error
from django.core.management.base import BaseCommand
from inventory.models import Book


# Map Open Library subjects to our genre choices
SUBJECT_TO_GENRE = {
    'fiction': 'fiction',
    'literary fiction': 'fiction',
    'novel': 'fiction',
    'science fiction': 'fantasy',
    'fantasy': 'fantasy',
    'romance': 'romance',
    'mystery': 'mystery',
    'detective': 'mystery',
    'thriller': 'mystery',
    'crime': 'mystery',
    'history': 'history',
    'biography': 'biography',
    'autobiography': 'biography',
    'memoir': 'biography',
    'science': 'science',
    'technology': 'technology',
    'computer': 'technology',
    'programming': 'technology',
    'self-help': 'self-help',
    'nonfiction': 'non-fiction',
    'non-fiction': 'non-fiction',
}

# Subjects to search for a diverse catalogue
SEARCH_SUBJECTS = [
    'fiction',
    'fantasy',
    'mystery',
    'science',
    'romance',
    'biography',
    'history',
    'technology',
    'self-help',
]


class Command(BaseCommand):
    help = 'Seed the database with books from the Open Library API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=5,
            help='Number of books to fetch per genre (default: 5)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing books before seeding',
        )

    def handle(self, *args, **options):
        count = options['count']
        clear = options['clear']

        if clear:
            deleted, _ = Book.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Deleted {deleted} existing books.'))

        total_added = 0

        for subject in SEARCH_SUBJECTS:
            self.stdout.write(f'Fetching "{subject}" books...')
            try:
                books_added = self._fetch_and_create(subject, count)
                total_added += books_added
                self.stdout.write(self.style.SUCCESS(f'  Added {books_added} books for "{subject}"'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  Error fetching "{subject}": {e}'))

        self.stdout.write(self.style.SUCCESS(f'\nDone! Added {total_added} books total.'))

    def _fetch_and_create(self, subject, limit):
        """Fetch books from Open Library and create Book objects."""
        url = f'https://openlibrary.org/search.json?subject={subject}&limit={limit}&fields=title,author_name,isbn,first_sentence,subject,cover_i,first_publish_year'

        req = urllib.request.Request(url, headers={'User-Agent': 'JhayBooks/1.0'})
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode())

        added = 0
        for doc in data.get('docs', []):
            title = doc.get('title', '').strip()
            if not title:
                continue

            # Skip duplicates
            if Book.objects.filter(title=title).exists():
                continue

            # Author
            authors = doc.get('author_name', [])
            author = authors[0] if authors else 'Unknown Author'

            # ISBN (first available)
            isbns = doc.get('isbn', [])
            isbn = ''
            for i in isbns:
                if len(i) == 13:
                    isbn = i
                    break
            if not isbn and isbns:
                isbn = isbns[0][:13]

            # Description from first sentence
            first_sentence = doc.get('first_sentence', [])
            description = first_sentence[0] if first_sentence else ''

            # Genre mapping
            subjects = doc.get('subject', [])
            genre = self._map_genre(subjects, subject)

            # Cover image
            cover_id = doc.get('cover_i')
            cover_url = f'https://covers.openlibrary.org/b/id/{cover_id}-L.jpg' if cover_id else ''

            # Random stock 1-5
            copies = random.randint(1, 5)

            Book.objects.create(
                title=title[:200],
                author=author[:150],
                isbn=isbn,
                description=description,
                genre=genre,
                copies_available=copies,
                cover_image_url=cover_url,
                is_active=True,
            )
            added += 1

        return added

    def _map_genre(self, subjects, fallback_subject):
        """Map Open Library subjects to our genre choices."""
        for s in subjects:
            s_lower = s.lower().strip()
            if s_lower in SUBJECT_TO_GENRE:
                return SUBJECT_TO_GENRE[s_lower]
        # Fallback to the search subject
        return SUBJECT_TO_GENRE.get(fallback_subject, 'other')
