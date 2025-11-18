from django.db import models

# Create your models here.

class Title(models.Model):
    # Using ISBN as primary key
    ISBN = models.CharField(
        max_length=17,  # ISBN-13 is 13 digits + hyphens, ISBN-10 is 10
        primary_key=True,
        verbose_name='ISBN'
    )
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    publisher = models.CharField(max_length=100)
    publication_year = models.PositiveIntegerField()
    genre = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)  # Added description field

    def __str__(self):
        return f"{self.title} by {self.author}"


class BookStatus(models.TextChoices):
    BORROWED = 'BORROWED', 'Borrowed'
    AVAILABLE = 'AVAILABLE', 'Available'
    UNAVAILABLE = 'UNAVAILABLE', 'Unavailable'


class BookItem(models.Model):
    id = models.AutoField(primary_key=True)
    # Foreign key relationship to Title (One Title to Many BookItems)
    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,  # If title is deleted, all book items are deleted
        related_name='book_items',  # Allows title.book_items.all() to get all book items
        db_column='ISBN'  # Explicitly set the database column name
    )
    book_status = models.CharField(
        max_length=20,
        choices=BookStatus.choices,
        default=BookStatus.AVAILABLE
    )
    acquisition_date = models.DateField()

    def __str__(self):
        return f"BookItem {self.id} - {self.title.title} ({self.book_status})"

    class Meta:
        verbose_name = 'Book Item'
        verbose_name_plural = 'Book Items'