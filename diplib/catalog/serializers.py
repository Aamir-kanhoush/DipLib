from rest_framework import serializers
from .models import Title, BookItem, BookStatus


class TitleSerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()
    available_count = serializers.SerializerMethodField()

    class Meta:
        model = Title
        fields = [
            'ISBN', 'title', 'author', 'publisher',
            'publication_year', 'genre', 'description',
            'book_count', 'available_count'
        ]
        read_only_fields = ['book_count', 'available_count']

    def get_book_count(self, obj):
        return obj.book_items.count()

    def get_available_count(self, obj):
        return obj.book_items.filter(book_status=BookStatus.AVAILABLE).count()


class BookItemSerializer(serializers.ModelSerializer):
    title_info = TitleSerializer(source='title', read_only=True)
    title_name = serializers.CharField(source='title.title', read_only=True)
    author = serializers.CharField(source='title.author', read_only=True)

    class Meta:
        model = BookItem
        fields = [
            'id', 'title', 'title_info', 'title_name', 'author',
            'book_status', 'acquisition_date'
        ]
        read_only_fields = ['id', 'title_info', 'title_name', 'author']


class BookItemCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookItem
        fields = ['title', 'acquisition_date']


class BookItemUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookItem
        fields = ['book_status']


class TitleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Title
        fields = [
            'ISBN', 'title', 'author', 'publisher',
            'publication_year', 'genre', 'description'
        ]