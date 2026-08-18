from django.db import models
from django.conf import settings
from django.db.models import Q




# ---------------------------------------------------------
# Profile
# رابطه با User: یک‌به‌یک (1:1)
# ---------------------------------------------------------
# these two functions are used to define the upload paths for avatar and cover images(make a dir for each user)
def avatar_upload_path(instance, filename):
    return f'profiles/{instance.user.username}/avatar/{filename}'
def cover_upload_path(instance, filename):
    return f'profiles/{instance.user.username}/cover/{filename}'

class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    name = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)
    cover_image = models.ImageField(upload_to=cover_upload_path, blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f'Profile of {self.user.username}'


# ---------------------------------------------------------
# Post
# رابطه با User: چند‌به‌یک (هر پست یک نویسنده دارد)
# رابطه با Hashtag: چندبه‌چند
# ---------------------------------------------------------
class Post(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
    )
    content = models.TextField(max_length=280)
    hashtags = models.ManyToManyField(
        'Hashtag',
        related_name='posts',
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username}: {self.content[:30]}'


# ---------------------------------------------------------
# Comment
# رابطه با User: چند‌به‌یک
# رابطه با Post: چند‌به‌یک
# رابطه با خودش (self): چند‌به‌یک (برای ریپلای/کامنت تودرتو)
# ---------------------------------------------------------
class Comment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='replies',
        null=True,
        blank=True,
    )
    content = models.TextField(max_length=280)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user.username} on post {self.post_id}'


# ---------------------------------------------------------
# Like
# رابطه با User: چند‌به‌یک
# رابطه با Post: چند‌به‌یک (nullable)
# رابطه با Comment: چند‌به‌یک (nullable)
# دقیقاً یکی از post یا comment باید پر باشد
# ---------------------------------------------------------
class Like(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes',
        null=True,
        blank=True,
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes',
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    (Q(post__isnull=False) & Q(comment__isnull=True)) |
                    (Q(post__isnull=True) & Q(comment__isnull=False))
                ),
                name='like_either_post_or_comment',
            ),
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_user_post_like',
                condition=Q(post__isnull=False),
            ),
            models.UniqueConstraint(
                fields=['user', 'comment'],
                name='unique_user_comment_like',
                condition=Q(comment__isnull=False),
            ),
        ]

    def __str__(self):
        target = self.post or self.comment
        return f'{self.user.username} likes {target}'


# ---------------------------------------------------------
# Follow
# رابطه با User: دو رابطه‌ی جدا (follower / following)
# جدول واسط برای رابطه‌ی چندبه‌چند User <-> User
# ---------------------------------------------------------
class Follow(models.Model):
    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='following',  # کسانی که این کاربر دنبال می‌کند
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='followers',  # کسانی که این کاربر را دنبال می‌کنند
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'following'],
                name='unique_follow_relationship',
            ),
            models.CheckConstraint(
                condition=~Q(follower=models.F('following')),
                name='cannot_follow_self',
            ),
        ]

    def __str__(self):
        return f'{self.follower.username} -> {self.following.username}'


# ---------------------------------------------------------
# Media


# رابطه با Post: چند‌به‌یک (هر پست چند رسانه دارد)
# ---------------------------------------------------------
class Media(models.Model):
    IMAGE = 'image'
    VIDEO = 'video'
    MEDIA_TYPE_CHOICES = [
        (IMAGE, 'Image'),
        (VIDEO, 'Video'),
    ]

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='media',
    )

    def file_upload_path(instance, filename):
        return f'post_media/{instance.post.user.username}/{filename}'

    file = models.FileField(upload_to=file_upload_path)
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES)

    def __str__(self):
        return f'{self.media_type} for post {self.post_id}'


# ---------------------------------------------------------
# Hashtag
# رابطه با Post: چندبه‌چند (تعریف شده در Post.hashtags)
# ---------------------------------------------------------
class Hashtag(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return f'#{self.name}'


# ---------------------------------------------------------
# Notification
# رابطه با User: دو رابطه‌ی جدا (recipient / actor)
# رابطه با Post: چند‌به‌یک (nullable)
# رابطه با Comment: چند‌به‌یک (nullable)
# ---------------------------------------------------------
class Notification(models.Model):
    LIKE = 'like'
    COMMENT = 'comment'
    FOLLOW = 'follow'
    VERB_CHOICES = [
        (LIKE, 'Like'),
        (COMMENT, 'Comment'),
        (FOLLOW, 'Follow'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications_received',
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications_sent',
    )
    verb = models.CharField(max_length=10, choices=VERB_CHOICES)
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.actor.username} -> {self.recipient.username}: {self.verb}'

class SavedPost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='saved_posts')
    post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name='saved_by')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['user', 'post'],name='unique_saved_post',)]

    def str(self):
        return f'{self.user.username} saved post {self.post_id}'

