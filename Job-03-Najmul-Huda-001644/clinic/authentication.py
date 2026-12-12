from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

class CustomTokenAuthentication(TokenAuthentication):
    """Read `token: Token <key>` instead of Authorization."""
    def authenticate(self, request):
        header = request.META.get('HTTP_TOKEN', '').split()
        if not header:
            return None
        if len(header) != 2 or header[0].lower() != 'token':
            raise AuthenticationFailed('Use token: Token <key>')
        return self.authenticate_credentials(header[1])
