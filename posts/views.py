from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404

from .forms import PostForm, ReportForm
from .models import Post, PostImage, PostFlag
from profiles.models import UserProfile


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
    user = get_object_or_404(UserProfile, username=post.author)

    if post.is_public == False and request.user != post.author and request.user.is_staff == False:
        return render(request, "404.html", status=404)

    return render(request, "posts/post_detail.html", {"post": post, "author_user" : user})


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)

    if request.method == "POST":
        post.delete()
        return redirect("home")

    return redirect("post_detail", pk=pk)

@login_required
def flag_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.method == "POST":
        reason = request.POST.get("reason", "")
        PostFlag.objects.create(
            post=post,
            flagged_by=request.user,
            reason=reason,
        )
        messages.success(request, "Your report has been submitted.")

    return redirect("posts:post_detail", pk=pk)

@login_required
def post_private(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)

    if request.method == "POST":
        post.is_public = False
        post.save()

    return redirect("posts:post_detail", pk=pk)

@login_required
def post_unprivate(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)

    if request.method == "POST":
        post.is_public = True
        post.save()

    return redirect("posts:post_detail", pk=pk)

@login_required
def post_report(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            PostFlag.objects.create(
                post=post,
                flagged_by=request.user,
                reason=form.cleaned_data["reason"],
            )
            messages.success(request, "Your report has been submitted.")
            return redirect("posts:post_detail", pk=pk)
    else:
        form = ReportForm()

    return render(request, "posts/report_post.html", {"form": form, "post": post})

@staff_member_required
def post_admin(request):
    flags = PostFlag.objects.filter(resolved=False).order_by("-created_at")
    return render(request, "posts/post_admin.html", {"flags": flags})

@staff_member_required
def resolve_flag(request, flag_id):
    flag = get_object_or_404(PostFlag, id=flag_id)
    title = flag.post.title
    flag.resolved = True
    flag.save()
    messages.success(request, "{} has been marked as resolved.".format(title))
    return redirect("posts:post_admin")

@staff_member_required
def delete_post_admin(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    title = post.title
    post.delete()
    messages.success(request, "{} has been deleted.".format(title))
    return redirect("posts:post_admin")