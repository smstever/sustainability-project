from django.shortcuts import render, redirect
from .google.oauth import get_auth_url

def login(request):
  return render(request, 'login/index.html')

def google_login(request):
  return redirect(get_auth_url())
