from rest_framework import permissions

class IsOwnerOrStaff(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Админы и модераторы могут всё
        if request.user.role in ['admin', 'moderator']:
            return True
        # Обычный пользователь — только свои заявки
        return obj.creator == request.user