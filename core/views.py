from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, PostForm, CommentForm
from .models import Profile, Post, Comment
from django.contrib.auth.models import User
from django.core.paginator import Paginator


def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST, request.FILES)  # <-- important pour les fichiers
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Créer le profile avec l'avatar
            avatar = form.cleaned_data.get('avatar')
            Profile.objects.create(user=user, avatar=avatar)

            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'core/signup.html', {'form': form})

@login_required
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    profile = user.profile
    posts = Post.objects.filter(author=user).order_by('-created_at')
    is_following = profile.followers.filter(id=request.user.profile.id).exists()
    return render(request, 'core/profile.html', {
        'profile': profile, 'posts': posts, 'is_following': is_following
    })

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('post_detail', post_id=post.id)
    else:
        form = PostForm()
    return render(request, 'core/post_form.html', {'form': form})

@login_required
def post_edit(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('post_detail', post_id=post.id)
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_detail', post_id=post.id)
    else:
        form = PostForm(instance=post)
    return render(request, 'core/post_form.html', {'form': form})

@login_required
def post_delete(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user == post.author:
        post.delete()
    return redirect('home')

def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.all().order_by('created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            return redirect('post_detail', post_id=post.id)
    else:
        form = CommentForm()

    return render(request, 'core/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form
    })

@login_required
def follow_toggle(request, username):
    target_user = get_object_or_404(User, username=username)
    profile = target_user.profile
    user_profile = request.user.profile

    if user_profile != profile:
        if profile.followers.filter(id=user_profile.id).exists():
            profile.followers.remove(user_profile)
        else:
            profile.followers.add(user_profile)
    return redirect('profile', username=username)

from .forms import PostForm

def home(request):
    posts_list = Post.objects.all().order_by('-created_at')
    paginator = Paginator(posts_list, 5)  # 5 posts par page
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    if request.method == 'POST' and request.user.is_authenticated:
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    else:
        form = PostForm()

    return render(request, 'core/home.html', {'posts': posts, 'form': form})

@login_required
def feed_view(request):
    user_profile = request.user.profile
    posts_list = Post.objects.filter(author__profile__in=user_profile.following.all()).order_by('-created_at')

    paginator = Paginator(posts_list, 5)  # 5 posts par page
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    return render(request, 'core/feed.html', {'posts': posts})

@login_required
def comment_edit(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if request.user != comment.author:
        return redirect('post_detail', post_id=comment.post.id)
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('post_detail', post_id=comment.post.id)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'core/comment_form.html', {'form': form})

@login_required
def comment_delete(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post_id = comment.post.id
    if request.user == comment.author:
        comment.delete()
    return redirect('post_detail', post_id=post_id)
