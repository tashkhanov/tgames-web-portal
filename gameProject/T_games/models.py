from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from django.urls import reverse


class Category(models.Model):
    title = models.CharField(max_length=60, verbose_name='Название категории')

    def __str__(self):
        return self.title

    # Умная ссылка
    def get_absolute_url(self):
        return reverse('category', kwargs={'pk': self.pk})

    class Meta:
        verbose_name = 'Категорию'
        verbose_name_plural = 'Категории'


class Game(models.Model):
    title = models.CharField(max_length=150, verbose_name='Название игры')
    description = models.TextField(verbose_name='Описание')
    released = models.CharField(max_length=30, verbose_name='Дата выхода')
    developer = models.CharField(max_length=100, verbose_name='Разработчики')
    publisher = models.CharField(max_length=100, verbose_name='Издатель')
    category = models.ManyToManyField(Category, verbose_name='Категория игры')
    photo = models.ImageField(upload_to='images/', verbose_name='Фото игры')
    video = models.FileField(upload_to='videos/', null=True, blank=True,
                             verbose_name='Трейлер')  # null=True, blank=True  - поле не обязательное
    trailer = models.TextField(verbose_name='Ссылка трейлера игры с Ютуба', null=True,
                               blank=True, )  # Ссылка на трейлер с Ютуба
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')
    views = models.ManyToManyField('Ip', verbose_name='Просмотры игры', null=True, blank=True)
    torrent = models.FileField(upload_to='torrent/', null=True, blank=True, verbose_name='Торрент игры')
    banner = models.ImageField(upload_to='banner/', null=True, blank=True, verbose_name='Банер игры')

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('game', kwargs={'pk': self.pk})

    # Метод получения кол-ва комментариев
    def count_comment(self):
        if self.comment_set.all():
            return self.comment_set.all().count()
        else:
            return 0

    def count_views(self):
        if self.views:
            return self.views.count()
        else:
            return 0

    count_comment.short_description = 'Кол-во комметариев'
    count_views.short_description = 'Просмотры'

    class Meta:
        verbose_name = 'Игру'
        verbose_name_plural = 'Игры'


class SystemRequirement(models.Model):
    op_system = models.CharField(max_length=150, verbose_name='Операционная система')
    processor = models.CharField(max_length=150, verbose_name='Процессор')
    op_memory = models.CharField(max_length=150, verbose_name='Оперативая память (ОЗУ)')
    video_card = models.CharField(max_length=150, verbose_name='Видео карта')
    hard_memory = models.CharField(max_length=150, verbose_name='Память на диске')
    game = models.OneToOneField(Game, on_delete=models.CASCADE, verbose_name='Игра')

    def __str__(self):
        return f'Систменые требования игры {self.game.title}'

    class Meta:
        verbose_name = 'Системные требования'
        verbose_name_plural = 'Системные требования'


class Comment(models.Model):
    text = models.CharField(max_length=300, verbose_name='Текст комментария')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, verbose_name='Игра')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')

    def __str__(self):
        return f'Комментарий от {self.author.username} для игры {self.game.title}'

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class ProfileUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    photo = models.ImageField(upload_to='profile/', verbose_name='Фото профиля', null=True, blank=True)
    is_online = models.BooleanField(default=False, verbose_name='Статус профиля')
    about = models.CharField(max_length=250, verbose_name='О себе', null=True, blank=True)
    location = models.CharField(max_length=50, verbose_name='Место нахождение', null=True, blank=True)

    def __str__(self):
        return f'Профиль пользователя {self.user.username}'

    def get_photo(self):
        if self.photo:
            return self.photo.url
        else:
            return 'https://i.ytimg.com/vi/Hcz9Vb9O4jg/hqdefault.jpg'

    def count_comment(self):
        if self.user.comment_set.all():
            return self.user.comment_set.all().count()
        else:
            return 0

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'


class Ip(models.Model):
    ip = models.CharField(max_length=100, verbose_name='API посетителей')

    def __str__(self):
        return self.ip

    class Meta:
        verbose_name = 'API посетителя'
        verbose_name_plural = 'API посетителей'
