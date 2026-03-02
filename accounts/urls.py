from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('farmer/verification/', views.farmer_verification_view, name='farmer_verification'),
    path('farmer/dashboard/', views.farmer_dashboard_view, name='farmer_dashboard'),
]
