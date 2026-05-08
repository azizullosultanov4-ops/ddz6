from django.core.cache import cache
from django.contrib.auth import get_user_model
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .serializers import UserSerializer

User = get_user_model()


class UserDetailView(RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]
    lookup_field = 'pk'

    def retrieve(self, request, *args, **kwargs):
        pk = self.kwargs['pk']
        cache_key = f'user_{pk}'
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=60 * 60)
        return response


class UserMeCacheView(RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        cache_key = f'user_{user.pk}'
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response({'cached': True, 'data': cached_data})

        serializer = self.get_serializer(user)
        cache.set(cache_key, serializer.data, timeout=60 * 60)
        return Response({'cached': False, 'data': serializer.data})
