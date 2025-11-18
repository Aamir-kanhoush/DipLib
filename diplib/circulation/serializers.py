from rest_framework import serializers
from .models import Patron, Borrowing
from catalog.models import BookItem
from catalog.serializers import BookItemSerializer


class PatronSerializer(serializers.ModelSerializer):
    active_borrowings_count = serializers.SerializerMethodField()
    total_borrowings_count = serializers.SerializerMethodField()

    class Meta:
        model = Patron
        fields = [
            'id', 'first_name', 'last_name', 'email',
            'phone_number', 'address', 'full_name',
            'active_borrowings_count', 'total_borrowings_count'
        ]
        read_only_fields = [
            'id', 'full_name', 'active_borrowings_count',
            'total_borrowings_count'
        ]

    def get_active_borrowings_count(self, obj):
        return obj.borrowings.filter(return_date__isnull=True).count()

    def get_total_borrowings_count(self, obj):
        return obj.borrowings.count()


class PatronCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patron
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'address']


class BorrowingSerializer(serializers.ModelSerializer):
    patron_info = PatronSerializer(source='patron', read_only=True)
    book_item_info = BookItemSerializer(source='book_item', read_only=True)
    patron_name = serializers.CharField(source='patron.full_name', read_only=True)
    book_title = serializers.CharField(source='book_item.title.title', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    status = serializers.CharField(read_only=True)

    class Meta:
        model = Borrowing
        fields = [
            'id', 'book_item', 'patron', 'patron_info', 'book_item_info',
            'patron_name', 'book_title', 'borrow_date', 'due_date',
            'return_date', 'is_overdue', 'status'
        ]
        read_only_fields = [
            'id', 'borrow_date', 'is_overdue', 'status',
            'patron_info', 'book_item_info', 'patron_name', 'book_title'
        ]


class BorrowingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ['book_item', 'patron', 'due_date']

    def validate_book_item(self, value):
        # Check if book is available
        if value.book_status != 'AVAILABLE':
            raise serializers.ValidationError("This book is not available for borrowing")
        return value

    def validate(self, data):
        # Check if patron already has too many active borrowings
        active_borrowings = Borrowing.objects.filter(
            patron=data['patron'],
            return_date__isnull=True
        ).count()

        if active_borrowings >= 5:  # Limit of 5 books per patron
            raise serializers.ValidationError("Patron has reached the maximum number of active borrowings")

        return data


class BorrowingReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ['return_date']

    def update(self, instance, validated_data):
        instance.return_date = validated_data.get('return_date')
        instance.save()

        # Update book status to available
        book_item = instance.book_item
        book_item.book_status = 'AVAILABLE'
        book_item.save()

        return instance