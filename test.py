from accounts.models import RegistrationAdmin
from django.contrib.auth.hashers import make_password

RegistrationAdmin.objects.create(
    username="Deep@1904",
    email="dshreyaskar@gmail.com",
    password=make_password(
        "Deep@192219"
    )
)