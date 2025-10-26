from django.shortcuts import render, HttpResponse

def messages(request):
  return HttpResponse("<h1>Messages home</h1>")
