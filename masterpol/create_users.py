import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'masterpol.settings')
django.setup()

from django.contrib.auth.models import User, Group

# Создаём группы
admin_group, _ = Group.objects.get_or_create(name='Администраторы')
manager_group, _ = Group.objects.get_or_create(name='Менеджеры')

# Создаём администратора
admin_user, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@oknapro.ru',
        'is_staff': True,
        'is_superuser': True,
    }
)
if created:
    admin_user.set_password('Admin12345!')
    admin_user.save()
admin_user.groups.add(admin_group)
print(f"Администратор: {'создан' if created else 'уже существует'}")

# Создаём менеджера
manager_user, created = User.objects.get_or_create(
    username='manager',
    defaults={
        'email': 'manager@oknapro.ru',
        'is_staff': True,
        'is_superuser': False,
    }
)
if created:
    manager_user.set_password('Manager12345!')
    manager_user.save()
manager_user.groups.add(manager_group)
print(f"Менеджер: {'создан' if created else 'уже существует'}")