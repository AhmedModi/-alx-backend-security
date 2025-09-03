from django.utils.deprecation import MiddlewareMixin
from ip_tracking.models import RequestLog
import requests

class GeolocationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        ip_address = self.get_client_ip(request)
        geolocation_data = self.get_geolocation_data(ip_address)

        # Log the request with geolocation data
        RequestLog.objects.create(
            ip_address=ip_address,
            timestamp=request.timestamp,
            path=request.path,
            country=geolocation_data.get('country'),
            city=geolocation_data.get('city')
        )

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_geolocation_data(self, ip_address):
        response = requests.get(f'https://ipapi.co/{ip_address}/json/')
        if response.status_code == 200:
            return response.json()
        return {}