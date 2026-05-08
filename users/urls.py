from django.urls import path

from .views import UserDetailView, UserMeCacheView

urlpatterns = [
    path('users/<int:pk>/', UserDetailView.as_view(), name='user-detail'),
    path('users/me/cache/', UserMeCacheView.as_view(), name='user-me-cache'),
]
