from django.shortcuts import render

# Create your views here.
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils import timezone
from django.db.models import Q
from .models import Patron, Borrowing
from .serializers import (
    PatronSerializer, PatronCreateSerializer,
    BorrowingSerializer, BorrowingCreateSerializer, BorrowingReturnSerializer
)


# Patron Views
class PatronListCreateView(generics.ListCreateAPIView):
    queryset = Patron.objects.all().prefetch_related('borrowings')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = []
    search_fields = ['first_name', 'last_name', 'email']
    ordering_fields = ['first_name', 'last_name', 'id']
    ordering = ['last_name', 'first_name']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PatronCreateSerializer
        return PatronSerializer


class PatronDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Patron.objects.all().prefetch_related('borrowings')
    serializer_class = PatronSerializer


class PatronBorrowingsView(generics.ListAPIView):
    serializer_class = BorrowingSerializer

    def get_queryset(self):
        patron_id = self.kwargs['patron_id']
        return Borrowing.objects.filter(
            patron_id=patron_id
        ).select_related('patron', 'book_item', 'book_item__title')


# Borrowing Views
class BorrowingListCreateView(generics.ListCreateAPIView):
    queryset = Borrowing.objects.all().select_related(
        'patron', 'book_item', 'book_item__title'
    )
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['patron', 'book_item', 'return_date']
    search_fields = [
        'patron__first_name', 'patron__last_name',
        'book_item__title__title', 'book_item__title__author'
    ]
    ordering_fields = ['borrow_date', 'due_date', 'return_date']
    ordering = ['-borrow_date']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BorrowingCreateSerializer
        return BorrowingSerializer


class BorrowingDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Borrowing.objects.all().select_related(
        'patron', 'book_item', 'book_item__title'
    )
    serializer_class = BorrowingSerializer


class ActiveBorrowingsView(generics.ListAPIView):
    serializer_class = BorrowingSerializer

    def get_queryset(self):
        return Borrowing.objects.filter(
            return_date__isnull=True
        ).select_related('patron', 'book_item', 'book_item__title')


class OverdueBorrowingsView(generics.ListAPIView):
    serializer_class = BorrowingSerializer

    def get_queryset(self):
        today = timezone.now().date()
        return Borrowing.objects.filter(
            return_date__isnull=True,
            due_date__lt=today
        ).select_related('patron', 'book_item', 'book_item__title')


class BorrowingReturnView(generics.UpdateAPIView):
    queryset = Borrowing.objects.all()
    serializer_class = BorrowingReturnSerializer
    http_method_names = ['patch']

    def perform_update(self, serializer):
        return_date = timezone.now().date()
        serializer.save(return_date=return_date)