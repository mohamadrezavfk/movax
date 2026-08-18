from django import forms
from .models import Profile,Post,Comment
from  django.contrib.auth.forms import UserCreationForm

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'avatar', 'cover_image', 'birth_date']

        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Tell people about yourself',
            }),
            'birth_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                }
            ),
        }



class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'compose-textarea',
                'placeholder': "What's happening?",
                'rows': 3,
                'maxlength': 280,
                'id': 'id_post_content',
                'data-autosize': 'true',
                'data-maxlength': '280',
                'data-counter-target': '#post-counter',
                'data-submit-target': '#post-submit',
            }),
        }


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'you@example.com',
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

        def init(self, *args, **kwargs):
            super().init(*args, **kwargs)
            self.fields['username'].widget.attrs.update({
                'class': 'form-control',
                'placeholder': 'Choose a username',
                'autofocus': True,
            })
            self.fields['password1'].widget.attrs.update({
                'class': 'form-control',
                'placeholder': 'Create a password',
            })
            self.fields['password2'].widget.attrs.update({
                'class': 'form-control',
                'placeholder': 'Confirm password',
            })
            # پیام‌های راهنمای پیش‌فرض جنگو رو حذف می‌کنیم چون شلوغن، خودت بعداً می‌تونی سفارشی‌شون کنی
            for field in self.fields.values():
                field.help_text = None


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'placeholder': 'Post your reply',
                'rows': 2,
                'maxlength': 280,
                'data-autosize': 'true',
            }),
        }