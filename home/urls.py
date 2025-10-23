from django.urls import path
from . import views

urlpatterns = [
    # Bosh sahifa
    path('', views.home, name='home'),
    
    # Biz haqimizda
    path('about/', views.about, name='about'),
    
    # Yangiliklar/Tadbirlar
    path('events/', views.events_list, name='events'),
    path('events/<slug:slug>/', views.event_detail, name='event_detail'),
    
    # Tadbirlar kalendari
    path('calendar/', views.calendar_view, name='calendar'),
    
    # Fanlar (Faculty o'rniga Subject)
    path('subjects/', views.subjects_list, name='subjects'),
    path('subjects/<slug:slug>/', views.subject_detail, name='subject_detail'),
    
    # O'qituvchilar
    path('teachers/', views.teachers_list, name='teachers'),
    path('teachers/<int:pk>/', views.teacher_detail, name='teacher_detail'),
    
    # Kontakt
    path('contact/', views.contact, name='contact'),
    
    # Qo'shimcha sahifalar
    path('meyoriy/', views.meyoriy, name='meyoriy'),
    path('metodik/', views.metodik, name='metodik'),
    path('mustaqil/', views.mustaqil, name='mustaqil'),
    path('fanmashgulotlari/', views.fanmashgulotlari, name='fanmashgulotlari'),
    
    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # ADMIN PANEL
    path('admin-panel/about/', views.admin_about, name='admin_about'),
    path('admin-panel/contact/', views.admin_contact, name='admin_contact'),
]