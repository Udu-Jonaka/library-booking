from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'copies_available', 'is_active', 'date_added')
    list_filter = ('genre', 'is_active')
    search_fields = ('title', 'author', 'isbn')
    list_editable = ('copies_available', 'is_active')
    ordering = ('-date_added',)