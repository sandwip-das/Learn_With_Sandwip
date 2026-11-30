import pytest
from django.contrib.auth import get_user_model

from apps.identity.models import AccountStatus

User = get_user_model()


@pytest.mark.django_db
def test_create_superuser_and_authentication_gate():
    user = User.objects.create_superuser(
        username="sandwip_test",
        email="SandipDas050@gmail.com",
        password="test-password-1234",
    )
    assert user.is_superuser is True
    assert user.is_staff is True
    assert user.is_active is True
    assert user.email == "sandipdas050@gmail.com"
    assert user.public_id is not None
    assert user.can_authenticate is True

    user.account_status = AccountStatus.SUSPENDED
    user.save()
    assert user.can_authenticate is False
