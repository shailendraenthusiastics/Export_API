from django.urls import path
from .views import CreateUserAPIView,ExportAPIView
urlpatterns =[
    path('create-user/',CreateUserAPIView.as_view(), name='create-user'),
    path('export-users/',ExportAPIView.as_view(), name='export-users'),
]