from django.urls import path
from .views import home,edit_profile, post_detail, profile_view,create_post, search, notifications,toggle_follow,post_delete,signup,add_comment,hashtag_detail, toggle_like,toggle_save_post,show_saved_post
from django.contrib.auth import views as auth_views


urlpatterns = [
    path("login/",auth_views.LoginView.as_view(template_name="social/login.html"),name="login",),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('',home, name='home'),
    path('edit-profile/', edit_profile, name='edit_profile'),
    path('profile/<str:username>/', profile_view, name='profile_view'),
    path('posts/create/', create_post, name='create_post'),
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('post/<int:post_id>/delete', post_delete, name='post_delete'),
    path('search/', search, name='search'),
    path('notifications/', notifications, name='notifications'),
    path('profile/<str:username>/follow',toggle_follow,name='toggle_follow'),
    path('signup/',signup,name='signUp'),
    path('post/<int:post_id>/comment/',add_comment,name='add_comment'),
    path('hashtag/<str:tag_name>/',hashtag_detail,name='hashtag_detail'),
    path('post/<int:post_id>/like/',toggle_like,{'target_type': 'post'},name='toggle_post_like'),
    path('comment/<int:comment_id>/like/',toggle_like,{'target_type': 'comment'},name='toggle_comment_like'),
    path('post/<int:post_id>/save',toggle_save_post,name='toggle_save_post'),
    path('posts/<str:username>/saved',show_saved_post,name = 'show_saved_post')
]
