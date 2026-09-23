from django.urls import path
from .views import RegisterCustomerView, CustomerListView, MyCustomerProfileView

app_name = "customers"

urlpatterns = [
    path("register/", RegisterCustomerView.as_view(), name="register"),
    path("", CustomerListView.as_view(), name="list"),
    path("me/", MyCustomerProfileView.as_view(), name="me"),
]
