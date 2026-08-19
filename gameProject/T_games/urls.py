from django.urls import path
from .views import *

urlpatterns = [
    # path('', main_page, name='main'),
    # path('category/<int:pk>/', game_by_category, name='category'),
    # path('game/<int:pk>/', game_detail, name='game'),
    # path('login/', login_user_view, name='login'),

    path('', GameList.as_view(), name='main'),
    path('category/<int:pk>/', GameByCategory.as_view(), name='category'),
    path('game/<int:pk>/', GameDetail.as_view(), name='game'),
    path('login/', LoginUser.as_view(), name='login'),
    path('logout/', logout_user_view, name='logout'),
    path('register/', register_user_view, name='register'),
    path('search/', SearchGame.as_view(), name='search'),
    path('download/<int:pk>/', download_torrent, name='download'),
    path('save_comment/<int:pk>/', save_comment, name='save_comment'),
    path('change_comment/<int:pk>/', CommentUpdate.as_view(), name='change_comment'),
    path('delete_comment/<int:pk>/', comment_delete, name='delete_comment'),
    path('profile/<int:pk>/', profile_user, name='profile'),
    path('edit_account_profile/', edit_account_profile, name='edit'),

]

