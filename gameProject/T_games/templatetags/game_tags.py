from T_games.models import Category, Game
from django import template

register = template.Library()


@register.simple_tag()
def get_categories():
    categories = Category.objects.all()
    return categories


@register.simple_tag()
def get_new_games():
    games = Game.objects.all().order_by('-created_at')[:3]
    return games
