from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.admin.views.decorators import staff_member_required

# Faqat mavjud modellarni import qilish
from .models import Teacher, Student, Subject, News, ContactMessage, CustomUser, Test, Lesson


def home(request):
    """Bosh sahifa"""
    recent_news = News.objects.filter(is_published=True)[:6]
    subjects = Subject.objects.filter(is_active=True)[:4]
    
    context = {
        'recent_news': recent_news,
        'subjects': subjects,
    }
    return render(request, 'home/index.html', context)


def about(request):
    """Biz haqimizda sahifasi"""
    # Real statistika ma'lumotlarini olish
    subjects_count = Subject.objects.filter(is_active=True).count()
    teachers_count = Teacher.objects.filter(is_active=True).count()
    students_count = Student.objects.filter(is_active=True).count()
    
    # Testlar sonini hisoblash
    tests_count = Test.objects.filter(is_published=True).count()
    
    context = {
        'subjects_count': subjects_count,
        'teachers_count': teachers_count,
        'students_count': students_count,
        'tests_count': tests_count,
    }
    return render(request, 'home/about.html', context)


def events_list(request):
    """Barcha yangiliklar/tadbirlar ro'yxati"""
    news = News.objects.filter(is_published=True).order_by('-date', '-created_at')
    
    # Qidiruv
    search_query = request.GET.get('search', '')
    if search_query:
        news = news.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(short_description__icontains=search_query)
        )
    
    # Kategoriya filtri
    category = request.GET.get('category')
    if category:
        news = news.filter(category=category)
    
    # Pagination
    paginator = Paginator(news, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'events': page_obj,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'search_query': search_query,
    }
    return render(request, 'home/events.html', context)


def calendar_view(request):
    """Tadbirlar kalendari"""
    # Barcha nashr qilingan yangiliklar/tadbirlarni olish
    events = News.objects.filter(is_published=True).order_by('date')
    
    # Kategoriya filtri
    category = request.GET.get('category')
    if category:
        events = events.filter(category=category)
    
    context = {
        'events': events,
    }
    return render(request, 'home/calendar.html', context)


def event_detail(request, slug):
    """Yangilik/Tadbir tafsilotlari"""
    news = get_object_or_404(News, slug=slug, is_published=True)
    
    # Ko'rishlar sonini oshirish
    news.increment_views()
    
    # O'xshash yangiliklar
    related_news = News.objects.filter(
        is_published=True,
        category=news.category
    ).exclude(id=news.id).order_by('-date')[:3]
    
    context = {
        'event': news,
        'news': news,
        'related_events': related_news,
    }
    return render(request, 'home/event_detail.html', context)


def subjects_list(request):
    """Fanlar ro'yxati"""
    subjects = Subject.objects.filter(is_active=True)
    
    # Qidiruv
    search_query = request.GET.get('search', '')
    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'subjects': subjects,
        'search_query': search_query,
    }
    return render(request, 'home/subjects.html', context)


def subject_detail(request, slug):
    """Fan tafsilotlari"""
    subject = get_object_or_404(Subject, slug=slug, is_active=True)
    
    # Ko'rishlar sonini oshirish
    subject.increment_views()
    
    # Mavzular
    lessons = subject.lessons.filter(is_published=True).order_by('order')
    
    # Testlar
    tests = subject.tests.filter(is_published=True)
    
    context = {
        'subject': subject,
        'lessons': lessons,
        'tests': tests,
    }
    return render(request, 'home/subject_detail.html', context)


def teachers_list(request):
    """O'qituvchilar ro'yxati"""
    teachers = Teacher.objects.filter(is_active=True).select_related('user')
    
    # Mutaxassislik bo'yicha filter
    specialization = request.GET.get('specialization')
    if specialization:
        teachers = teachers.filter(specialization__icontains=specialization)
    
    # Ilmiy daraja bo'yicha filter
    degree = request.GET.get('degree')
    if degree:
        teachers = teachers.filter(degree=degree)
    
    context = {
        'teachers': teachers,
    }
    return render(request, 'home/teachers.html', context)


def teacher_detail(request, pk):
    """O'qituvchi tafsilotlari"""
    teacher = get_object_or_404(Teacher, pk=pk, is_active=True)
    
    # O'qituvchining fanlari
    subjects = teacher.subjects.filter(is_active=True)
    
    context = {
        'teacher': teacher,
        'subjects': subjects,
    }
    return render(request, 'home/teacher_detail.html', context)


def contact(request):
    """Kontakt forma - about sahifasidan ham ishlaydi"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject', '')
        message = request.POST.get('message')
        
        if name and email and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, 'Xabaringiz muvaffaqiyatli yuborildi! Tez orada siz bilan bog\'lanamiz.')
        else:
            messages.error(request, 'Iltimos, barcha majburiy maydonlarni to\'ldiring.')
        
        # Agar about sahifasidan yuborilgan bo'lsa, about ga qaytarish
        referer = request.META.get('HTTP_REFERER', '')
        if 'about' in referer:
            return redirect('about')
        return redirect('contact')
    
    return render(request, 'home/contact.html')


def meyoriy(request):
    """Me'yoriy hujjatlar sahifasi"""
    return render(request, 'home/meyoriy.html')


def metodik(request):
    """Metodik ishlanmalar sahifasi"""
    return render(request, 'home/metodik.html')


def mustaqil(request):
    """Mustaqil ta'lim sahifasi"""
    return render(request, 'home/mustaqil.html')


def fanmashgulotlari(request):
    """Fan mashg'ulotlari sahifasi"""
    return render(request, 'home/fanmashgulotlari.html')


def register(request):
    """Ro'yxatdan o'tish"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        role = request.POST.get('role', 'student')
        
        # Validatsiya
        if password != password2:
            messages.error(request, 'Parollar mos emas!')
            return redirect('register')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Bu foydalanuvchi nomi band!')
            return redirect('register')
        
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Bu email allaqachon ro\'yxatdan o\'tgan!')
            return redirect('register')
        
        # User yaratish
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        
        login(request, user)
        messages.success(request, f'Xush kelibsiz, {user.username}! Siz muvaffaqiyatli ro\'yxatdan o\'tdingiz.')
        return redirect('home')
    
    return render(request, 'home/register.html')


def user_login(request):
    """Kirish"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Foydalanuvchi nomi yoki parol noto\'g\'ri!')
    
    return render(request, 'home/login.html')


def user_logout(request):
    """Chiqish"""
    logout(request)
    messages.success(request, 'Siz tizimdan chiqdingiz.')
    return redirect('home')


# ======================== ADMIN PANEL VIEWS ========================

@staff_member_required
def admin_about(request):
    """Admin panel - About sahifasi"""
    subjects_count = Subject.objects.filter(is_active=True).count()
    teachers_count = Teacher.objects.filter(is_active=True).count()
    students_count = Student.objects.filter(is_active=True).count()
    news_count = News.objects.filter(is_published=True).count()
    
    context = {
        'subjects_count': subjects_count,
        'teachers_count': teachers_count,
        'students_count': students_count,
        'news_count': news_count,
    }
    return render(request, 'admin/about.html', context)


@staff_member_required
def admin_contact(request):
    """Admin panel - Contact sahifasi"""
    recent_messages = ContactMessage.objects.all().order_by('-created_at')[:10]
    
    context = {
        'messages': recent_messages,
    }
    return render(request, 'admin/contact.html', context)