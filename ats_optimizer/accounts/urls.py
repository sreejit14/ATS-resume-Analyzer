from django.urls import path
from .views import (
    ClearHistoryView,
    ProfileView,
    UserLoginView,
    UserLogoutView,
    UserRegisterView,
)

app_name = 'accounts'

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('register/', UserRegisterView.as_view(), name='register'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/clear-history/', ClearHistoryView.as_view(), name='clear_history'),
]
