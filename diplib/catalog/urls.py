from django.urls import path, include
from . import views

urlpatterns = [
    # Title URLs
    path('titles/', views.TitleListCreateView.as_view(), name='title-list-create'),
    path('titles/<str:ISBN>/', views.TitleDetailView.as_view(), name='title-detail'),
    path('titles/search/', views.TitleSearchView.as_view(), name='title-search'),

    # BookItem URLs
    path('book-items/', views.BookItemListCreateView.as_view(), name='bookitem-list-create'),
    path('book-items/<int:pk>/', views.BookItemDetailView.as_view(), name='bookitem-detail'),
    path('book-items/available/', views.AvailableBookItemsView.as_view(), name='available-bookitems'),
    path('book-items/<int:pk>/status/', views.BookItemStatusUpdateView.as_view(), name='bookitem-status-update'),
]