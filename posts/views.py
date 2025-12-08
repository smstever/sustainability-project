from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .forms import PostForm
from .models import Post, PostImage


@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        files = request.FILES.getlist("images")

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            if "is_public" not in request.POST:
                post.is_public = False
            post.save()

            for f in files:
                PostImage.objects.create(post=post, image=f)

            return redirect("home")
    else:
        form = PostForm(initial={"is_public": True})

    return render(request, "posts/post_form.html", {"form": form})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "posts/post_detail.html", {"post": post})


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)

    if request.method == "POST":
        post.delete()
        return redirect("home")

    return redirect("post_detail", pk=pk)

def post_admin(request):
    return render(request, "posts/post_admin.html")
