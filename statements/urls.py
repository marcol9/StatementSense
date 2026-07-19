from django.urls import path

from . import views

app_name = "statements"

urlpatterns = [
    path("", views.upload_view, name="upload"),
    path("<int:pk>/", views.detail_view, name="detail"),
    path("<int:pk>/delete/", views.delete_view, name="delete"),
]
