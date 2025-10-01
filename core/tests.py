from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Post

class PostTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='12345')
        self.post = Post.objects.create(author=self.user, content='Test post')

    def test_post_creation(self):
        self.assertEqual(self.post.content, 'Test post')
        self.assertEqual(self.post.author, self.user)

    def test_home_status_code(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_post_create_requires_login(self):
        response = self.client.get(reverse('post_create'))
        self.assertRedirects(response, '/login/?next=' + reverse('post_create'))

    def test_post_update_permission(self):
        user2 = User.objects.create_user(username='other', password='123')
        self.client.login(username='other', password='123')
        response = self.client.post(reverse('post_edit', args=[self.post.id]), {'content': 'Hack'})
        self.assertNotEqual(Post.objects.get(id=self.post.id).content, 'Hack')
