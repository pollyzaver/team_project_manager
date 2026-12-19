"""Тесты пользовательской модели."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command

User = get_user_model()


def test_user_model_is_custom():
    assert User._meta.label == "users.User"


def test_create_user(user):
    assert user.pk is not None
    assert user.name == "Тестовый пользователь"
    assert str(user) == "Тестовый пользователь"
    assert user.is_active and not user.is_staff and not user.is_superuser


def test_password_is_hashed(user):
    assert user.password != "test_password123"
    assert user.password.startswith("pbkdf2_")
    assert user.check_password("test_password123")
    assert not user.check_password("wrong")


def test_str_falls_back_to_username(db):
    u = User.objects.create_user(username="nobody", password="x12345678")
    assert str(u) == "nobody"


def test_required_fields():
    assert User.REQUIRED_FIELDS == ["email", "name"]


def test_team_members_relation(user, project):
    from team_pages.models import Team

    team = Team.objects.create(name="Команда", project=project)
    user.team = team
    user.save()
    assert list(team.members.all()) == [user]


def test_manager_group_command(user):
    call_command("setup_manager_group")
    group = Group.objects.get(name="Менеджеры задач")
    codenames = set(group.permissions.values_list("codename", flat=True))
    assert codenames == {"view_task", "change_task", "complete_any_task"}
    assert not user.has_perm("task_pages.change_task")
    user.groups.add(group)
    user = User.objects.get(pk=user.pk)  # сбрасываем кеш прав
    assert user.has_perm("task_pages.change_task")


def test_individual_permission_add_and_remove(user):
    perm = Permission.objects.get(codename="complete_any_task")
    user.user_permissions.add(perm)
    assert User.objects.get(pk=user.pk).has_perm(
        "task_pages.complete_any_task"
    )
    user.user_permissions.remove(perm)
    assert not User.objects.get(pk=user.pk).has_perm(
        "task_pages.complete_any_task"
    )
