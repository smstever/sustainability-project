from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .forms import PostForm
from .models import Post, PostImage


@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        files = request.FILES.getlist("images")  # matches input name

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()

            for f in files:
                PostImage.objects.create(post=post, image=f)

            return redirect("home")  # or "post_detail", depending on what you want
    else:
        form = PostForm()

    return render(request, "posts/post_form.html", {"form": form})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "posts/post_detail.html", {"post": post})
