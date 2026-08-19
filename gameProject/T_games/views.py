from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.http import FileResponse
from django.shortcuts import render, redirect
from django.urls import reverse

from .models import Category, Game, SystemRequirement, Comment, ProfileUser, Ip
from .forms import LoginForm, RegisterForm, CommentForm, EditAccountForm, EditProfileUserForm
from django.views.generic import ListView, DetailView, UpdateView
from django.contrib.auth.views import LoginView
from .tests import get_client_ip


class GameList(ListView):
    model = Game
    context_object_name = 'games'
    template_name = 'T_games/index.html'
    ordering = '-created_at'
    extra_context = {
        'title': 'T-GAMES качай торрент и играй'
    }



class GameByCategory(GameList):

    def get_queryset(self):  # Метод что бы преназначить вывод данныз
        games = Game.objects.filter(category=self.kwargs['pk']).order_by('-created_at')
        return games

    def get_context_data(self, *, object_list=None, **kwargs):  # Метод для отправки доп инфо на страницу
        context = super(GameByCategory, self).get_context_data()
        category = Category.objects.get(pk=self.kwargs['pk'])
        context['title'] = f'T-GAMES {category.title}'
        return context


class GameDetail(DetailView):
    model = Game
    context_object_name = 'game'

    def get_context_data(self, **kwargs):
        context = super(GameDetail, self).get_context_data()
        game = context['game']
        system = SystemRequirement.objects.get(game=game)
        same_games = Game.objects.filter(category__in=game.category.all())
        context['system'] = system
        context['same_games'] = same_games.exclude(pk=game.pk).distinct()[:3]
        context['form'] = CommentForm()
        context['comments'] = Comment.objects.filter(game=game)

        # Логика сохранения ip для просмотров
        ip = get_client_ip(self.request)
        if Ip.objects.filter(ip=ip).exists():
            game.views.add(Ip.objects.get(ip=ip))
        else:
            Ip.objects.create(ip=ip)
            game.views.add(Ip.objects.get(ip=ip))

        return context


class LoginUser(LoginView):
    form_class = LoginForm
    template_name = 'T_games/login.html'
    next_page = 'main'
    redirect_authenticated_user = 'main'
    extra_context = {
        'title': 'Авторизация'
    }


def logout_user_view(request):
    logout(request)
    return redirect('main')


def register_user_view(request):
    if request.user.is_authenticated:
        return redirect('main')

    else:
        if request.method == 'POST':
            form = RegisterForm(data=request.POST)
            if form.is_valid():
                user = form.save()
                profile = ProfileUser.objects.create(user=user)
                profile.save()
                return redirect('login')
        else:
            form = RegisterForm()

        context = {
            'title': 'Регистрация',
            'form': form
        }

        return render(request, 'T_games/register.html', context)


class SearchGame(GameList):

    def get_queryset(self):
        print(self.request.GET)
        word = self.request.GET.get('q')
        games = Game.objects.filter(title__iregex=word).order_by('-created_at')
        return games


def download_torrent(request, pk):
    if request.user.is_authenticated:
        try:
            game = Game.objects.get(pk=pk)
            response = FileResponse(open(game.torrent.path, mode='rb'))
            response['Content-Type'] = 'application/octet-stream'
            response['Content-Disposition'] = 'attachment; filename=%s' % game.torrent.name
            return response
        except:
            return redirect('main')
    else:
        return redirect('login')


def save_comment(request, pk):
    if request.user.is_authenticated and request.method == 'POST':
        try:
            game = Game.objects.get(pk=pk)
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.author = request.user
                comment.game = game
                comment.save()

            return redirect('game', game.pk)
        except:
            return redirect('main')
    else:
        return redirect('login')


class CommentUpdate(UpdateView):
    form_class = CommentForm
    model = Comment

    def get_success_url(self):
        comment = Comment.objects.get(pk=self.kwargs['pk'])
        return reverse('game', kwargs={'pk': comment.game.pk})

    def form_valid(self, form):
        try:
            comment = Comment.objects.get(pk=self.kwargs['pk'])
            if self.request.user == comment.author and self.request.user.is_authenticated:
                return super(CommentUpdate, self).form_valid(form)
            else:
                return redirect('main')
        except:
            return redirect('main')


def comment_delete(request, pk):
    if request.user.is_authenticated:
        try:
            comment = Comment.objects.get(pk=pk, author=request.user)
            comment.delete()
            return redirect('game', comment.game.pk)
        except:
            return redirect('main')
    else:
        return redirect('main')





def profile_user(request, pk):
    if request.user.is_authenticated:
        try:
            profile = ProfileUser.objects.get(user=pk)
            context = {
                'title': f'Профиль {profile.user.username}',
                'profile': profile,
                'account_form': EditAccountForm(instance=request.user),
                'profile_form': EditProfileUserForm(instance=request.user.profileuser)
            }
            return render(request, 'T_games/profile.html', context)
        except:
            return redirect('main')
    else:
        return redirect('login')



def edit_account_profile(request):
    if request.user.is_authenticated and request.method == 'POST':
        account_form = EditAccountForm(request.POST, instance=request.user)
        profile_form = EditProfileUserForm(request.POST, request.FILES, instance=request.user.profileuser)
        if account_form.is_valid() and profile_form.is_valid():
            profile_form.save()
            account_form.save()

            data = account_form.cleaned_data
            user = User.objects.get(id=request.user.id)
            if user.check_password(data['old_password']):
                if data['old_password'] != data['new_password'] and data['new_password'] == data['new_password2']:
                    user.set_password(data['new_password'])
                    user.save()
                    update_session_auth_hash(request, user)

            return redirect('profile', user.pk)

    else:
        return redirect('login')















