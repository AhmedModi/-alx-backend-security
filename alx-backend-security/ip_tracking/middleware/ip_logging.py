class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip_address = self.get_client_ip(request)
        timestamp = self.get_current_timestamp()
        path = request.path

        self.log_request(ip_address, timestamp, path)

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_current_timestamp(self):
        from django.utils import timezone
        return timezone.now()

    def log_request(self, ip_address, timestamp, path):
        from .models import RequestLog
        RequestLog.objects.create(ip_address=ip_address, timestamp=timestamp, path=path)