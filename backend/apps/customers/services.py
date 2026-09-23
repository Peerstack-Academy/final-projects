from django.db import transaction
from apps.users.models import User
from .models import Customer


class CustomerService:
    @staticmethod
    @transaction.atomic
    def register_customer(data: dict) -> Customer:
        user = User.objects.create_user(
            email=data["email"], password=data["password"], role=User.Role.CUSTOMER
        )
        customer = Customer.objects.create(
            user=user,
            first_name=data["first_name"],
            last_name=data["last_name"],
            date_of_birth=data.get("date_of_birth"),
            phone_number=data.get("phone_number", ""),
            shipping_address=data.get("shipping_address", ""),
            billing_address=data.get("billing_address", ""),
        )
        return customer

    @staticmethod
    def update_customer(customer: Customer, data: dict) -> Customer:
        for field, value in data.items():
            setattr(customer, field, value)
        customer.save()
        return customer
