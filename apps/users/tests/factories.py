import factory
from django.utils import timezone
from faker import Faker

from ..models import Otp, User

fake = Faker()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    is_active = True
    is_verified = False
    password = factory.PostGenerationMethodCall("set_password", "testpass123")

    class Params:
        verified = factory.Trait(is_verified=True)
        unverified = factory.Trait(is_verified=False)
        inactive = factory.Trait(is_active=False)
        superuser = factory.Trait(is_staff=True, is_superuser=True, is_active=True, is_verified=True)


class OtpFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Otp

    user = factory.SubFactory(UserFactory)
    otp_code = factory.LazyFunction(lambda: f"{fake.random_int(min=100000, max=999999):06d}")
    created_at = factory.LazyFunction(timezone.now)
    expires_at = factory.LazyAttribute(lambda obj: obj.created_at + timezone.timedelta(minutes=2))

    class Params:
        expired = factory.Trait(
            created_at=factory.LazyFunction(lambda: timezone.now() - timezone.timedelta(minutes=5)),
            expires_at=factory.LazyAttribute(lambda obj: obj.created_at + timezone.timedelta(minutes=2)),
        )
