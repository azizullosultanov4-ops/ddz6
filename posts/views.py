from django.db.models import Q
from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Post
from .permissions import IsAuthor, IsAuthorOrAdmin, IsModeratorOrAdmin
from .serializers import PostSerializer

User = get_user_model()


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('author').all()
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated()]
        if self.action in ['partial_update', 'update']:
            return [IsAuthenticated(), IsAuthor()]
        if self.action == 'destroy':
            return [IsAuthenticated(), IsAuthorOrAdmin()]
        if self.action == 'publish':
            return [IsAuthenticated(), IsModeratorOrAdmin()]
        if self.action == 'retrieve':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        if self.action == 'list':
            return Post.objects.filter(is_published=True).select_related('author')

        user = self.request.user
        if user.is_authenticated and (user.is_staff or user.is_superuser):
            return Post.objects.all().select_related('author')
        if user.is_authenticated:
            return Post.objects.filter(Q(is_published=True) | Q(author=user)).select_related('author')
        return Post.objects.filter(is_published=True).select_related('author')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, is_published=False)

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        post = self.get_object()
        post.is_published = True
        post.save(update_fields=['is_published'])
        serializer = self.get_serializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)
