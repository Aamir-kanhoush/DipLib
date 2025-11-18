from django.urls import path, include
from . import views

urlpatterns = [
    # Patron URLs
    path('patrons/', views.PatronListCreateView.as_view(), name='patron-list-create'),
    path('patrons/<int:pk>/', views.PatronDetailView.as_view(), name='patron-detail'),
    path('patrons/<int:patron_id>/borrowings/', views.PatronBorrowingsView.as_view(), name='patron-borrowings'),

    # Borrowing URLs
    path('borrowings/', views.BorrowingListCreateView.as_view(), name='borrowing-list-create'),
    path('borrowings/<int:pk>/', views.BorrowingDetailView.as_view(), name='borrowing-detail'),
    path('borrowings/active/', views.ActiveBorrowingsView.as_view(), name='active-borrowings'),
    path('borrowings/overdue/', views.OverdueBorrowingsView.as_view(), name='overdue-borrowings'),
    path('borrowings/<int:pk>/return/', views.BorrowingReturnView.as_view(), name='borrowing-return'),
]