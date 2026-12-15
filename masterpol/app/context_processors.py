from .permissions import is_admin, is_manager


def user_roles(request):
    """Добавляет информацию о ролях пользователя во все шаблоны"""
    if request.user.is_authenticated:
        return {
            'is_admin_user': is_admin(request.user),
            'is_manager_user': is_manager(request.user),
        }
    return {
        'is_admin_user': False,
        'is_manager_user': False,
    }