from django.contrib import admin
from .models import *
# Register your models here.

admin.site.register(Category)
# admin.site.register(Game)
admin.site.register(SystemRequirement)
admin.site.register(Comment)
admin.site.register(ProfileUser)
admin.site.register(Ip)


# Регистрацию модели на классе
class RequirementsInline(admin.TabularInline):
    model = SystemRequirement
    fk_name = 'game'
    extra = 1


@admin.register(Game)  # Декоратером указали классу для какой модели делаем регистрацию
class GameAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'count_views', 'count_comment',  'created_at')
    inlines = [RequirementsInline]
    list_display_links = ('id', 'title',)





