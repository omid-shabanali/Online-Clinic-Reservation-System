# from django.contrib.auth.models import User
#from lib2to3.fixes.fix_input import context

from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import LoginForm, UserEditForm
from django.db import IntegrityError
from appointments.models import Patient

from django.contrib import messages  # optional, if you prefer messages framework

# User

def user_login(request):
    # print(type(request))
    # print(request.user.first_name)
    # print(request.user.is_authenticated)
    # print(request.user.username)
    # print(request.user.is_anonymous)

    # user = request.user
    # print(user.is_anonymous)
    # print(user.first_name)

    # if request.user.is_authenticated:
    #     pass

    # request.user.first_name = 'reza'
    # request.user.save()

    # request.user
    # user = User.objects.get(username="omid")

    if request.user.is_authenticated:
        # return redirect('/')
        return redirect('/')

    if request.method == 'POST':
        # # print(request.POST.get('username'))
        # username = request.POST.get('username')
        # password = request.POST.get('password')
        # user = authenticate(request, username=username, password=password)
        # # print(user)
        # # print(user.first_name)
        # if user is not None:
        #     login(request, user)
        #     return redirect('home_app:home')
        form = LoginForm(request.POST)
        if form.is_valid():
            user = User.objects.get(username=form.cleaned_data['username'])
            login (request, user)
            # sms = request.
            return redirect('/')
    else:
        form = LoginForm()
    return render(request, 'account/login.html', {'form': form})



    # print(type(render(request, 'account/login.html', {})))
    # return render(request, 'account/login.html', {})

#HttpRequest
#HttpResponse


def user_register(request):
    context = {'errors': []}

    if request.user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password1 = (request.POST.get('password1') or '')
        password2 = (request.POST.get('password2') or '')

        # Validation
        if not username:
            context['errors'].append("Username is required.")
        if not email:
            context['errors'].append("Email is required.")
        if not password1 or not password2:
            context['errors'].append("Both password fields are required.")
        if password1 != password2:
            context['errors'].append("Passwords do not match.")
        if len(password1) < 4:
            context['errors'].append("Password must be at least 4 characters long.")
        if User.objects.filter(username=username).exists():
            context['errors'].append("This username is already taken.")
        if email and User.objects.filter(email=email).exists():
            context['errors'].append("This email is already in use.")

        if context['errors']:
            return render(request, 'account/register.html', context)

        try:
            user = User.objects.create_user(
                username=username,
                password=password1,
                email=email
            )
            # Create associated Patient profile
            Patient.objects.create(user=user, email=email)

        except IntegrityError:
            if User.objects.filter(username=username).exists():
                context['errors'].append("This username is already taken.")
            elif email and User.objects.filter(email=email).exists():
                context['errors'].append("This email is already in use.")
            else:
                context['errors'].append("Account could not be created due to a server error. Please try again.")
            return render(request, 'account/register.html', context)

        except Exception:
            context['errors'].append("An unexpected error occurred. Please try again.")
            return render(request, 'account/register.html', context)

        login(request, user)
        return redirect('/')

    return render(request, "account/register.html", {})


def user_edit(request):
    user = request.user
    form = UserEditForm(instance=user)
    if request.method == 'POST':
        form = UserEditForm(instance=user, data=request.POST)
        if form.is_valid():
            form.save()

    def hi():
        return "Hi Im amirhossein amiri"
    var = {
        # "test": "amirhossein"
        # "test": hi
        "test": [1,2,3]
    }

    return render(request, "account/edit.html", {'form': form, 'var': var})

def user_logout(request):
    logout(request)
    return redirect('/')
