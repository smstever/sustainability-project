from django.shortcuts import render, redirect
from django.contrib.auth import logout
from .google.oauth import get_auth_url, handle_google_response

def login(request):
  return render(request, 'login/index.html')

def google_login(request):
  return redirect(get_auth_url(request))

def google_callback(request):
  return handle_google_response(request)

def signout(request):
  logout(request)
  return redirect('login')
