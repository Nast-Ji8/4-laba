from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Ticket, Comment, AuditLog

# Расширяем стандартную панель управления пользователем
class CustomUserAdmin(UserAdmin):
    # Указываем, какие поля показывать в списке пользователей
    list_display = ('username', 'email', 'role', 'is_staff', 'is_superuser')
    # Добавляем наше поле "role" в форму редактирования пользователя в админке
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные настройки корпоративного портала', {'fields': ('role',)}),
    )

# Регистрируем модели в админке
admin.site.register(User, CustomUserAdmin)
admin.site.register(Ticket)
admin.site.register(Comment)
admin.site.register(AuditLog)