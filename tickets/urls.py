from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ui_views, api_views

router = DefaultRouter()
router.register(r'tickets', api_views.TicketViewSet)

urlpatterns = [
    path('', ui_views.ticket_list, name='ticket_list'),
    path('ticket/<int:pk>/', ui_views.ticket_detail, name='ticket_detail'),
    path('ticket/new/', ui_views.ticket_create, name='ticket_create'),
    path('ticket/<int:pk>/edit/', ui_views.ticket_edit, name='ticket_edit'),
    path('moderator/', ui_views.moderator_panel, name='moderator_panel'),
    path('api/', include(router.urls)),
]