from django.shortcuts import render, redirect, reverse
from django.http.response import JsonResponse
import string
import random
from django.core.mail import send_mail
from .models import CaptchaModel
from django.views.decorators.http import require_http_methods
from .forms import RegisterForm, LoginForm
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.models import User

User = get_user_model()


@require_http_methods(['GET', 'POST'])
def zllogin(request):
    if request.method == 'GET':
        return render(request, 'login.html')
    else:
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            remember = form.cleaned_data.get('remember')
            user = User.objects.filter(email=email).first()
            if user and user.check_password(password):
                # Log in
                login(request, user)
                # Check if "Remember me" was selected
                if not remember:
                    # If "Remember me" is not selected, set session expiry to 0 (expires when browser closes)
                    request.session.set_expiry(0)
                # If selected, keep default expiry time (2 weeks)
                return redirect('/')
            else:
                print('Incorrect email or password!')
                # form.add_error('email', 'Incorrect email or password!')
                # return render(request, 'login.html', context={"form": form})
                return redirect(reverse('zlauth:login'))


def zllogout(request):
    logout(request)
    return redirect('/')


@require_http_methods(['GET', 'POST'])
def register(request):
    if request.method == 'GET':
        return render(request, 'register.html')
    else:
        form = RegisterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            User.objects.create_user(email=email, username=username, password=password)
            return redirect(reverse('zlauth:login'))
        else:
            print(form.errors)
            # Redirect back to the registration page
            return redirect(reverse('zlauth:register'))
            # return render(request, 'register.html', context={"form": form})


def send_email_captcha(request):
    # ?email=xxx
    email = request.GET.get('email')
    if not email:
        return JsonResponse({"code": 400, "message": 'Email is required!'})
    # Generate a 4-digit random numeric captcha
    captcha = "".join(random.sample(string.digits, 4))
    # Store in the database
    CaptchaModel.objects.update_or_create(email=email, defaults={'captcha': captcha})
    send_mail(
        "Python Blog Registration Verification Code",
        message=f"Your verification code is: {captcha}",
        recipient_list=[email],
        from_email=None
    )
    return JsonResponse({"code": 200, "message": "Verification code sent successfully!"})
