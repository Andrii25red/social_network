from django.shortcuts import render, redirect
from .forms import User_form, user_edit_form, Profile_form, Publicaton_form
from django.contrib import messages
from django.db import IntegrityError
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, DetailView, ListView, View
from django.contrib.auth.models import User
from django.contrib.auth import login
from . import models
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile
from django.db.models import Q


# Create your views here.
def home_view(request):
    user = request.user
    return render(request, 'posts/home.html', {'user': user})

class Accaunt_about_views(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'posts/account.html'
    context_object_name = 'account_deteil'

    def get_object(self):
        return self.request.user

def add_user(request):
    if request.method == 'POST':
        form = User_form(request.POST)

        if form.is_valid():
            try:
                user = form.save()
                request.session['username'] = user.username
                return redirect('home')
            except IntegrityError:
                messages.error(request, 'Користувач з такою поштою вже заєрестрований')
        else:
            messages.error(request, 'Виникла помилка перевірте данні')
    else:
        form = User_form()
    return render(request, 'posts/register.html',{'form': form})

class profile_update_views(LoginRequiredMixin, View):
    def get(self, request):
        user_form = user_edit_form(instance=request.user)
        profile_form = Profile_form(instance=request.user.profile)
        return render(request, 'posts/edit_profil.html', {'user_form': user_form,
            'profile_form': profile_form})
    def post(self, request):
        user_form = user_edit_form(request.POST, instance=request.user)
        profile_form = Profile_form(request.POST, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            login(request, request.user)
            return redirect('home')
        return render(request, 'posts/edit_profil.html', {
            'user_form': user_form,
            'profile_form': profile_form
        })

def crop_to_aspect_ratio(image, target_ratio=(4, 3)):
    if image.mode in ('RGBA', 'LA'):
        image = image.convert('RGB')
    img_width, img_height = image.size
    target_w, target_h = target_ratio
    target_ratio_float = target_w / target_h
    current_ratio = img_width / img_height

    if current_ratio > target_ratio_float:
        # ширина надлишкова — обрізати по ширині
        new_width = int(img_height * target_ratio_float)
        offset = (img_width - new_width) // 2
        box = (offset, 0, offset + new_width, img_height)
    else:
        # висота надлишкова — обрізати по висоті
        new_height = int(img_width / target_ratio_float)
        offset = (img_height - new_height) // 2
        box = (0, offset, img_width, offset + new_height)

    return image.crop(box)

class Publication_create_view(LoginRequiredMixin, CreateView):
    model = models.Publication
    form_class = Publicaton_form
    template_name = 'posts/create_publication.html'
    def form_valid(self, form):
        files = self.request.FILES.getlist('media')
        if not files:
            form.add_error(None, 'Потрібно додати хоча б один файл медіа!')
            return self.form_invalid(form)
        if len (files) > 10:
            form.add_error(None, 'Максимум 10 файлів!')
            return self.form_invalid(form)
        publication = form.save(commit=False)
        publication.profile = self.request.user.profile
        publication.save()

        for file in files[:10]:
            if file.content_type.startswith('image/'):
                try:
                    with Image.open(file) as img:
                        img = crop_to_aspect_ratio(img)
                        buffer = BytesIO()
                        img_format = img.format if img.format else 'JPEG'
                        img.save(buffer, format=img_format)
                        buffer.seek(0)
                    django_file = ContentFile(buffer.read(), name= file.name)
                    models.MediaItem.objects.create(publication= publication, file= django_file)
                except Exception as e:
                    form.add_error(None, f"Не вдалося обробити файл {file.name}: {e}")
                    return self.form_invalid(form)
            else:
                models.MediaItem.objects.create(publication= publication, file= file)
        messages.success(self.request, 'Публікацію створено')
        return redirect('home')
    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form= form))


class SearchListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'posts/search.html'
    context_object_name = 'accounts_list'

    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            return User.objects.filter(Q(username__icontains=query) | Q(email__icontains=query))
        return User.objects.all()


class Profile_deteil_view(DetailView):
    model = User
    template_name = 'posts/profile_about.html'
    context_object_name = 'profile'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        publications = user.profile.publicatones.all()
        for pub in publications:
            pub.liked_by_user = pub.is_liked_by(self.request.user)    
        context['followers']= user.profile.followers.all()
        context['following']= User.objects.filter(profile__followers= user)
        context['publications']= publications
        return context
    
