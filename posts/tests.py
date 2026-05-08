from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Post


class PostAPITest(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='user', email='user@example.com', password='pass'
        )
        self.other = get_user_model().objects.create_user(
            username='other', email='other@example.com', password='pass'
        )
        self.admin = get_user_model().objects.create_superuser(
            username='admin', email='admin@example.com', password='pass'
        )
        self.post = Post.objects.create(
            title='Published', text='Published text', author=self.user, is_published=True
        )
        self.unpublished = Post.objects.create(
            title='Draft', text='Draft text', author=self.user, is_published=False
        )

    def test_list_published_posts(self):
        url = reverse('post-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_post_unpublished(self):
        self.client.login(username='user', password='pass')
        url = reverse('post-list')
        response = self.client.post(url, {'title': 'New', 'text': 'New text'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(response.data['is_published'])

    def test_author_can_edit_own_post(self):
        self.client.login(username='user', password='pass')
        url = reverse('post-detail', kwargs={'pk': self.post.pk})
        response = self.client.patch(url, {'text': 'Updated'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_cannot_edit(self):
        self.client.login(username='other', password='pass')
        url = reverse('post-detail', kwargs={'pk': self.post.pk})
        response = self.client.patch(url, {'text': 'Updated'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_can_publish(self):
        self.admin.is_staff = True
        self.admin.save()
        self.client.login(username='admin', password='pass')
        url = reverse('post-publish', kwargs={'pk': self.unpublished.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_published'])

    def test_regular_user_cannot_publish(self):
        self.client.login(username='user', password='pass')
        url = reverse('post-publish', kwargs={'pk': self.unpublished.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_any_post(self):
        self.client.login(username='admin', password='pass')
        url = reverse('post-detail', kwargs={'pk': self.post.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
