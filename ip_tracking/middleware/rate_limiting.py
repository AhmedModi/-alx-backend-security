from django.core.cache import cache
from django.http import JsonResponse
from django.utils.timezone import now
from django.conf import settings

class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit = getattr(settings, 'RATE_LIMIT', 100)  # Default limit
        self.rate_limit_window = getattr(settings, 'RATE_LIMIT_WINDOW', 60)  # In seconds

    def __call__(self, request):
        ip_address = self.get_client_ip(request)
        if self.is_rate_limited(ip_address):
            return JsonResponse({'error': 'Too many requests'}, status=429)

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def is_rate_limited(self, ip_address):
        cache_key = f'rate_limit_{ip_address}'
        request_count = cache.get(cache_key, 0)

        if request_count >= self.rate_limit:
            return True

        cache.set(cache_key, request_count + 1, self.rate_limit_window)
        return False