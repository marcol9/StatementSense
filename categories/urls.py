from django.urls import path

from . import views

app_name = "categories"

urlpatterns = [
    path("", views.overview_view, name="overview"),
    path("set-category/", views.set_category_view, name="set_category"),
]
