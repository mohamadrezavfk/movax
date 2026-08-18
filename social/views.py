from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from social.models import Profile,Post,Media,Follow,Like,Comment,Hashtag,SavedPost
from .forms import ProfileForm,PostForm,SignUpForm,CommentForm
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from  django.contrib.auth import login as auth_login
from django.http import HttpResponseForbidden
from django.contrib import messages
from .utils import extract_hashtags
from django.db.models import Q

from django.db.models import Exists, OuterRef

@login_required
def home(request):
    user_like_subquery = Like.objects.filter(user=request.user, post=OuterRef('pk'))
    # importand related method to fix q+1 problem ↓
    posts = Post.objects.annotate(user_has_liked=Exists(user_like_subquery)).select_related('user', 'user__profile').prefetch_related('media', 'hashtags').order_by('-created_at')
    return render(request, 'social/home.html', {'posts': posts})




@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            return redirect('profile_view', username=request.user.username)
    else:
        form = ProfileForm(instance=request.user.profile)

    return render(request, 'social/edit_profile.html', {'form': form})

@login_required
def profile_view(request, username):
    user_profile = Profile.objects.get(user__username=username)
    # show user posts:
    user_posts = user_profile.user.posts.all()

    is_following = False
    if request.user != user_profile.user:
        is_following = Follow.objects.filter(follower = request.user , following = user_profile.user).exists()

    following_count = user_profile.user.following.count()
    # user.followers (must use related name of module key, not key name!)
    follower_count = user_profile.user.followers.count()


    return render(request, 'social/profile_view.html', {'profile': user_profile, 'posts': user_posts,'is_following':is_following,'follower_count':follower_count,'following_count':following_count})

@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()

            files = request.FILES.getlist('media_files')
            for f in files:
                media_type = Media.VIDEO if f.content_type.startswith('video') else Media.IMAGE
                Media.objects.create(post = post,file = f,media_type = media_type)

            hashtag_names = extract_hashtags(post.content)
            for name in hashtag_names:
                tag,created = Hashtag.objects.get_or_create(name = name.lower())
                post.hashtags.add(tag)

            return redirect(home)
    else:
        form = PostForm()
    return render(request,'social/create_post.html',{'form':form})


def hashtag_detail(request,tag_name):
    tag = get_object_or_404(Hashtag,name = tag_name.lower())
    posts = tag.posts.all().order_by('-created_at')
    return render(request,'social/hashtag_detail.html',{'tag':tag,'posts':posts})


def post_detail(request, post_id):
    saved_subquery = SavedPost.objects.filter(user=request.user, post=OuterRef('pk'))
    # below line if before add is_saved condition to post object ↓
    # post = Post.objects.get(id=post_id)↓
    post = Post.objects.annotate(is_saved=Exists(saved_subquery)).get(id=post_id)
    # top-level comments only; each comment's replies are reached via comment.replies.all
    comments = post.comments.filter(parent_comment=None)
    # its condition for change like hart color ↓
    user_has_liked = Like.objects.filter(user = request.user,post = post).exists()

    posts = Post.objects.annotate(is_saved=Exists(saved_subquery))
    
    return render(request, 'social/post_detail.html', {'post': post, 'comments': comments,'user_has_liked':user_has_liked,'posts':posts})

def post_delete(request,post_id):
    post = get_object_or_404(Post,id=post_id)
    if request.user != post.user:
        return HttpResponseForbidden('you cant delete this post!')
    post.delete()
    messages.success(request,'Post deleted successfully...')
    return redirect('home')
    
    

@login_required
def search(request):
    query = request.GET.get('q', '').strip()
    context = None
    if query:
        if query.startswith('#'):
            tag_name = query[1:].lower()
            hashtags = Hashtag.objects.filter(name__icontains = tag_name)
        else:
            users = User.objects.filter(Q(username__icontains=query)|Q(profile__name__icontains=query)).select_related('profile')[:20]
            posts = Post.objects.filter(content__icontains=query).select_related('user','user__profile')[:20]
            hashtags = Hashtag.objects.filter(name__icontains = query)[0:10]
            context = {'query':query,'users':users,'posts':posts,'hashtags':hashtags}        
    return render(request, 'social/search.html', context)


@login_required
def notifications(request):
    notifications = request.user.notifications_received.all()
    return render(request, 'social/notifications.html', {'notifications': notifications})

@login_required
@require_POST
def toggle_follow(request,username):
    target_user = get_object_or_404(User,username=username)
    if target_user == request.user:
       return redirect('profile_view',username= username)
    follow_qs = Follow.objects.filter(follower = request.user , following = target_user)
    if follow_qs.exists():
        follow_qs.delete()
        # is_following is use for Ajax(if u want to add it later..)
        # is_following = False
    else:
        Follow.objects.create(follower = request.user , following = target_user)
        # is_following = True
        Notification.objects.create(recipient=target_user,actor = request.user,verb = Notification.FOLLOW)

    return redirect('profile_view',username = username)
from .models import Notification

@login_required
@require_POST
def toggle_like(request, target_type, post_id=None, comment_id=None):
    if target_type == 'post':
        taget_post = get_object_or_404(Post, id=post_id)
        filter_kwargs = {'user': request.user, 'post': taget_post}
        recipient = taget_post.user
    else:
        taget_comment = get_object_or_404(Comment, id=comment_id)
        filter_kwargs = {'user': request.user, 'comment': taget_comment}
        recipient = taget_comment.user

    like_qs = Like.objects.filter(**filter_kwargs)

    if like_qs.exists():
        like_qs.delete()
    else:
        Like.objects.create(**filter_kwargs)

        # فقط اگه کاربر خودش پست/کامنت خودش رو لایک نکرده باشه، نوتیف بساز
        if recipient != request.user:
            Notification.objects.create(
                recipient=recipient,
                actor=request.user,
                verb=Notification.LIKE,
                post=taget_post if target_type == 'post' else None,
                comment=taget_comment if target_type == 'comment' else None,
            )

    return redirect(request.META.get('HTTP_REFERER', 'home'))




    
    


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request=request,user=user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request,'social/signUp.html',{'form':form})

@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user
        comment.post = post

        parent_id = request.POST.get('parent_comment_id')
        recipient = post.user  # پیش‌فرض: صاحب پست

        if parent_id:
            parent_comment = get_object_or_404(Comment, id=parent_id, post=post)
            comment.parent_comment = parent_comment
            recipient = parent_comment.user  # اگه ریپلای بود، صاحب همون کامنت

        comment.save()

        if recipient != request.user:
            Notification.objects.create(
                recipient=recipient,
                actor=request.user,
                verb=Notification.COMMENT,
                post=post,
                comment=comment,
            )

    return redirect('post_detail', post_id=post.id)


@login_required
@require_POST
def toggle_save_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    saved_qs = SavedPost.objects.filter(user=request.user, post=post)

    if saved_qs.exists():
        saved_qs.delete()
    else:
        SavedPost.objects.create(user=request.user, post=post)

    return redirect(request.META.get('HTTP_REFERER', 'home'))

def show_saved_post(request,username):
    posts = Post.objects.filter(saved_by__user__username=username).select_related('user','user__profile').prefetch_related('media','hashtags').order_by('-created_at')
    
    return render(request,'social/saved.html',{'posts':posts,'username':username})