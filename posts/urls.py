from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from posts import views
from . import forms
urlpatterns = [
path('',views.home_view, name='home'),
path('register',views.add_user, name='register'),
path('login', auth_views.LoginView.as_view(template_name= 'posts/login.html', authentication_form= forms.User_password_form), name= 'login'),
path('logout', auth_views.LogoutView.as_view(next_page='/'), name= 'logout'),
path('account', views.Accaunt_about_views.as_view(), name='account'),
path('update-account', views.profile_update_views.as_view(), name='update_account'),
path('publications-add', views.Publication_create_view.as_view(), name='publications_add'),
path('search', views.SearchListView.as_view(), name= 'search'),
path('profile/<str:username>/', views.Profile_deteil_view.as_view(), name= 'profile')

]
