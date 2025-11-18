from django.db import models
from catalog.models import BookItem  # Import from your catalog app

# Create your models here.

class Patron(models.Model):
    id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)  # Assuming email should be unique
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Borrowing(models.Model):
    id = models.AutoField(primary_key=True)
    # Foreign key to BookItem from catalog app
    book_item = models.ForeignKey(
        BookItem,
        on_delete=models.PROTECT,  # Prevent deletion if book is borrowed
        related_name='borrowings'
    )
    # Foreign key to Patron
    patron = models.ForeignKey(
        Patron,
        on_delete=models.PROTECT,  # Prevent deletion if patron has active borrowings
        related_name='borrowings'
    )
    borrow_date = models.DateField(auto_now_add=True)  # Automatically set when created
    due_date = models.DateField()
    return_date = models.DateField(blank=True, null=True)  # Null when not returned yet

    def __str__(self):
        return f"Borrowing #{self.id} - {self.patron.full_name} - {self.book_item.title.title}"

    @property
    def is_overdue(self):
        from django.utils import timezone
        if self.return_date:
            return False  # Book has been returned
        return timezone.now().date() > self.due_date

    @property
    def status(self):
        if self.return_date:
            return "Returned"
        elif self.is_overdue:
            return "Overdue"
        else:
            return "Borrowed"

    class Meta:
        verbose_name = 'Borrowing Record'
        verbose_name_plural = 'Borrowing Records'
        # Ensure a book item can't be borrowed twice at the same time
        constraints = [
            models.UniqueConstraint(
                fields=['book_item'],
                condition=models.Q(return_date__isnull=True),
                name='unique_active_borrowing_per_book'
            )
        ]