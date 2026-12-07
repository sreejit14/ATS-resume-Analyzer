"""Authentication views: login, register, logout."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.views import View

from ..forms import RegisterForm, StyledLoginForm


class UserLoginView(LoginView):
    """Sign in existing users."""

    template_name = 'accounts/login.html'
    authentication_form = StyledLoginForm
    redirect_authenticated_user = True


class UserRegisterView(View):
    """Register a new user account and sign them in immediately."""

    template_name = 'accounts/register.html'
    form_class = RegisterForm

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your profile has been created.')
            return redirect('analyzer:upload')
        return render(request, self.template_name, {'form': form})


class UserLogoutView(LogoutView):
    """Log out the current user via POST."""

    next_page = 'analyzer:home'
