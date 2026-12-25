from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.authtoken.models import Token

class CustomTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('token')
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2:
            raise AuthenticationFailed('Invalid token header format.')

        keyword, key = parts
        if keyword.lower() != 'token':
            raise AuthenticationFailed('Token keyword must be Token.')

        try:
            token = Token.objects.select_related('user').get(key=key)
        except Token.DoesNotExist:
            raise AuthenticationFailed('Invalid token.')

        if not token.user.is_active:
            raise AuthenticationFailed('User account is inactive.')

        return (token.user, token)

    def authenticate_header(self, request):
        return 'Token'