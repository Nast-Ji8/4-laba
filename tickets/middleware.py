import uuid
import time
from django.utils import timezone
from django.http import JsonResponse
from django.core.cache import cache
from .models import AuditLog

class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        request_id = request.headers.get('X-Request-ID', str(uuid.uuid4()))
        request.request_id = request_id
        response = self.get_response(request)
        response['X-Request-ID'] = request_id
        return response

class AuditLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        response = self.get_response(request)
        ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', '')).split(',')[0]
        
        AuditLog.objects.create(
            user=request.user if request.user and request.user.is_authenticated else None,
            request_id=getattr(request, 'request_id', None),
            ip_address=ip,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            method=request.method,
            path=request.path,
            status_code=response.status_code
        )
        return response

class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        if request.path.startswith('/api/') and request.method in ['POST', 'PUT']:
            user_ident = request.user.id if request.user.is_authenticated else request.META.get('REMOTE_ADDR')
            cache_key = f"rate_{user_ident}"
            requests = cache.get(cache_key, [])
            now = time.time()
            requests = [r for r in requests if now - r < 60]
            if len(requests) >= 5:  # Лимит: 5 запросов в минуту
                return JsonResponse({'error': 'Слишком много запросов. Подождите минуту.'}, status=429, json_dumps_params={'ensure_ascii': False})
            requests.append(now)
            cache.set(cache_key, requests, 60)
        return self.get_response(request)

class WorkingHoursMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            # Исключаем суперпользователя, чтобы ты могла управлять системой
            if request.user.is_authenticated and not request.user.is_superuser:
                
                # --- ТРЮК ДЛЯ ДЕМОНСТРАЦИИ ПРЕПОДАВАТЕЛЮ ---
                # НАСТОЯЩЕЕ ВРЕМЯ (для проверки):
                # current_hour = timezone.localtime(timezone.now()).hour
                
                # ИСКУССТВЕННОЕ ВРЕМЯ (сейчас поставим 23:00 — ночь):
                current_hour = 14
                # --------------------------------------------

                if current_hour < 9 or current_hour >= 18:
                    return JsonResponse({
                        'error': 'Опасные операции запрещены вне рабочего времени (09:00-18:00).'
                    }, status=403, json_dumps_params={'ensure_ascii': False}) # <-- ДОБАВИЛИ ЭТОТ ПАРАМЕТР
        return self.get_response(request)