from django.shortcuts import render

# Create your views here.
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q
from .models import Title, BookItem, BookStatus
from .serializers import (
    TitleSerializer, TitleCreateSerializer,
    BookItemSerializer, BookItemCreateSerializer, BookItemUpdateSerializer
)


# Title Views
class TitleListCreateView(generics.ListCreateAPIView):
    queryset = Title.objects.all().prefetch_related('book_items')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['genre', 'author', 'publisher']
    search_fields = ['title', 'author', 'ISBN', 'description']
    ordering_fields = ['title', 'author', 'publication_year']
    ordering = ['title']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TitleCreateSerializer
        return TitleSerializer


class TitleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Title.objects.all().prefetch_related('book_items')
    serializer_class = TitleSerializer
    lookup_field = 'ISBN'


class TitleSearchView(generics.ListAPIView):
    serializer_class = TitleSerializer

    def get_queryset(self):
        queryset = Title.objects.all()
        search_query = self.request.query_params.get('q', None)
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(author__icontains=search_query) |
                Q(ISBN__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        return queryset


# BookItem Views
class BookItemListCreateView(generics.ListCreateAPIView):
    queryset = BookItem.objects.all().select_related('title')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['book_status', 'title__genre', 'title__author']
    search_fields = ['title__title', 'title__author', 'title__ISBN']
    ordering_fields = ['acquisition_date', 'id']
    ordering = ['-acquisition_date']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookItemCreateSerializer
        return BookItemSerializer


class BookItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = BookItem.objects.all().select_related('title')
    serializer_class = BookItemSerializer


class AvailableBookItemsView(generics.ListAPIView):
    serializer_class = BookItemSerializer

    def get_queryset(self):
        return BookItem.objects.filter(
            book_status=BookStatus.AVAILABLE
        ).select_related('title')


class BookItemStatusUpdateView(generics.UpdateAPIView):
    queryset = BookItem.objects.all()
    serializer_class = BookItemUpdateSerializer
    http_method_names = ['patch']

    def perform_update(self, serializer):
        instance = serializer.save()
        # You can add additional logic here when status changes
        return instance