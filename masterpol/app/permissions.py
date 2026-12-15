from functools import wraps
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages


def is_admin(user):
    """Проверка: является ли пользователь администратором"""
    if user.is_anonymous:
        return False
    return (user.is_superuser
            or user.groups.filter(name='Администраторы').exists())


def is_manager(user):
    """Проверка: является ли пользователь менеджером"""
    if user.is_anonymous:
        return False
    return (user.groups.filter(name='Менеджеры').exists()
            or (user.is_staff and not user.is_superuser))


def admin_required(view_func):
    """Декоратор: доступ только для администраторов"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_admin(request.user):
            messages.error(
                request,
                'У вас нет прав для выполнения этого действия. '
                'Обратитесь к администратору.'
            )
            return redirect(request.META.get('HTTP_REFERER', '/'))
        return view_func(request, *args, **kwargs)
    return wrapper