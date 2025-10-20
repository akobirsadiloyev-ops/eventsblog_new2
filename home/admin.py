from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    CustomUser, Teacher, Student, Subject, Lesson,
    Test, Question, Answer, TestResult, News, ContactMessage
)


# ============== CUSTOM USER ADMIN ==============
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'get_full_name_display', 'role', 'is_verified', 'is_active', 'date_joined']
    list_filter = ['role', 'is_verified', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    ordering = ['-date_joined']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Qoshimcha malumotlar', {
            'fields': ('role', 'phone', 'avatar', 'bio', 'date_of_birth', 'is_verified')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Qoshimcha malumotlar', {
            'fields': ('role', 'phone', 'email', 'first_name', 'last_name')
        }),
    )
    
    list_per_page = 25
    
    def get_full_name_display(self, obj):
        full_name = obj.get_full_name()
        return full_name if full_name else '-'
    get_full_name_display.short_description = 'To\'liq ism'
    
    actions = ['mark_as_verified', 'mark_as_unverified']
    
    def mark_as_verified(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} ta foydalanuvchi tasdiqlandi.')
    mark_as_verified.short_description = 'Tanlangan foydalanuvchilarni tasdiqlash'
    
    def mark_as_unverified(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} ta foydalanuvchi tasdiqdan chiqarildi.')
    mark_as_unverified.short_description = 'Tanlangan foydalanuvchilarni tasdiqdan chiqarish'


# ============== TEACHER ADMIN ==============
@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['get_teacher_name', 'degree', 'specialization', 'years_of_experience', 'rating', 'is_active']
    list_filter = ['degree', 'is_active', 'rating']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'specialization']
    ordering = ['-rating', '-years_of_experience']
    
    fieldsets = (
        ('Foydalanuvchi', {
            'fields': ('user',)
        }),
        ('Malumotlar', {
            'fields': ('degree', 'specialization', 'years_of_experience', 'rating', 'is_active')
        }),
    )
    
    list_per_page = 25
    
    def get_teacher_name(self, obj):
        full_name = obj.user.get_full_name()
        return full_name if full_name else obj.user.username
    get_teacher_name.short_description = 'Oqituvchi'
    get_teacher_name.admin_order_field = 'user__first_name'
    
    actions = ['activate_teachers', 'deactivate_teachers']
    
    def activate_teachers(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} ta oqituvchi faollashtirildi.')
    activate_teachers.short_description = 'Faollashtirish'
    
    def deactivate_teachers(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} ta oqituvchi faolsizlantirildi.')
    deactivate_teachers.short_description = 'Faolsizlantirish'


# ============== STUDENT ADMIN ==============
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['get_student_name', 'student_id', 'gpa', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'student_id']
    ordering = ['-created_at']
    readonly_fields = ['student_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Foydalanuvchi', {
            'fields': ('user',)
        }),
        ('Talaba malumotlari', {
            'fields': ('student_id', 'gpa', 'is_active')
        }),
        ('Vaqt belgilari', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    list_per_page = 25
    
    def get_student_name(self, obj):
        full_name = obj.user.get_full_name()
        return full_name if full_name else obj.user.username
    get_student_name.short_description = 'Talaba'
    get_student_name.admin_order_field = 'user__first_name'


# ============== LESSON INLINE ==============
class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ['title', 'order', 'duration_minutes', 'is_published']
    ordering = ['order']


# ============== TEST INLINE ==============
class TestInline(admin.TabularInline):
    model = Test
    extra = 0
    fields = ['title', 'difficulty', 'duration_minutes', 'is_published']
    show_change_link = True


# ============== SUBJECT ADMIN ==============
@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'get_teachers_count', 'credits', 'hours', 'views_count', 'is_active']
    list_filter = ['is_active', 'credits', 'created_at']
    search_fields = ['name', 'code', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['teachers']
    ordering = ['name']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('name', 'slug', 'code', 'short_description', 'description', 'image')
        }),
        ('Akademik malumotlar', {
            'fields': ('teachers', 'credits', 'hours')
        }),
        ('Holat', {
            'fields': ('is_active', 'views_count')
        }),
    )
    
    readonly_fields = ['views_count']
    inlines = [LessonInline, TestInline]
    list_per_page = 25
    
    def get_teachers_count(self, obj):
        count = obj.teachers.count()
        return f'{count} ta'
    get_teachers_count.short_description = 'Oqituvchilar'
    
    actions = ['activate_subjects', 'deactivate_subjects']
    
    def activate_subjects(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} ta fan faollashtirildi.')
    activate_subjects.short_description = 'Faollashtirish'
    
    def deactivate_subjects(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} ta fan faolsizlantirildi.')
    deactivate_subjects.short_description = 'Faolsizlantirish'


# ============== LESSON ADMIN ==============
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'order', 'duration_minutes', 'is_published', 'created_at']
    list_filter = ['is_published', 'subject', 'created_at']
    search_fields = ['title', 'content', 'subject__name']
    ordering = ['subject', 'order']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('subject', 'title', 'order', 'duration_minutes')
        }),
        ('Kontent', {
            'fields': ('content', 'video_url', 'file')
        }),
        ('Holat', {
            'fields': ('is_published',)
        }),
    )
    
    list_per_page = 25
    
    actions = ['publish_lessons', 'unpublish_lessons']
    
    def publish_lessons(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} ta mavzu nashr qilindi.')
    publish_lessons.short_description = 'Nashr qilish'
    
    def unpublish_lessons(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} ta mavzu nashrdan chiqarildi.')
    unpublish_lessons.short_description = 'Nashrdan chiqarish'


# ============== ANSWER INLINE ==============
class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    fields = ['text', 'is_correct', 'order']
    ordering = ['order']


# ============== QUESTION INLINE ==============
class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    fields = ['text', 'points', 'order']
    show_change_link = True
    ordering = ['order']


# ============== TEST ADMIN ==============
@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'difficulty', 'get_questions_count', 'duration_minutes', 'passing_score', 'is_published']
    list_filter = ['difficulty', 'is_published', 'subject', 'created_at']
    search_fields = ['title', 'description', 'subject__name']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('subject', 'title', 'description', 'difficulty')
        }),
        ('Sozlamalar', {
            'fields': ('duration_minutes', 'passing_score', 'is_published')
        }),
    )
    
    inlines = [QuestionInline]
    list_per_page = 25
    
    def get_questions_count(self, obj):
        count = obj.questions.count()
        return f'{count} ta'
    get_questions_count.short_description = 'Savollar'
    
    actions = ['publish_tests', 'unpublish_tests']
    
    def publish_tests(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} ta test nashr qilindi.')
    publish_tests.short_description = 'Nashr qilish'
    
    def unpublish_tests(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} ta test nashrdan chiqarildi.')
    unpublish_tests.short_description = 'Nashrdan chiqarish'


# ============== QUESTION ADMIN ==============
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['get_question_text', 'test', 'points', 'order', 'get_answers_count']
    list_filter = ['test', 'points']
    search_fields = ['text', 'test__title']
    ordering = ['test', 'order']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('test', 'text', 'image', 'points', 'order')
        }),
    )
    
    inlines = [AnswerInline]
    list_per_page = 25
    
    def get_question_text(self, obj):
        return obj.text[:100] + '...' if len(obj.text) > 100 else obj.text
    get_question_text.short_description = 'Savol'
    
    def get_answers_count(self, obj):
        count = obj.answers.count()
        correct_count = obj.answers.filter(is_correct=True).count()
        return f'{count} ta ({correct_count} togri)'
    get_answers_count.short_description = 'Javoblar'


# ============== ANSWER ADMIN ==============
@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['text', 'question', 'is_correct', 'order']
    list_filter = ['is_correct', 'question__test']
    search_fields = ['text', 'question__text']
    ordering = ['question', 'order']
    
    list_per_page = 25


# ============== TEST RESULT ADMIN ==============
@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ['get_student_name', 'test', 'percentage', 'is_passed', 'correct_answers', 'total_questions', 'created_at']
    list_filter = ['is_passed', 'test', 'created_at']
    search_fields = ['student__user__username', 'student__user__first_name', 'student__user__last_name', 'test__title']
    ordering = ['-created_at']
    readonly_fields = ['student', 'test', 'score', 'total_questions', 'correct_answers', 'percentage', 'is_passed', 'time_spent_minutes', 'created_at']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('student', 'test', 'created_at')
        }),
        ('Natijalar', {
            'fields': ('score', 'total_questions', 'correct_answers', 'percentage', 'is_passed', 'time_spent_minutes')
        }),
    )
    
    list_per_page = 25
    
    def get_student_name(self, obj):
        full_name = obj.student.user.get_full_name()
        return full_name if full_name else obj.student.user.username
    get_student_name.short_description = 'Talaba'
    get_student_name.admin_order_field = 'student__user__first_name'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


# ============== NEWS ADMIN ==============
@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'date', 'is_published', 'views_count', 'created_at']
    list_filter = ['category', 'is_published', 'date', 'created_at']
    search_fields = ['title', 'content', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-date', '-created_at']
    
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('title', 'slug', 'category', 'date')
        }),
        ('Kontent', {
            'fields': ('short_description', 'content', 'image')
        }),
        ('Holat', {
            'fields': ('is_published', 'views_count')
        }),
    )
    
    readonly_fields = ['views_count']
    list_per_page = 25
    
    actions = ['publish_news', 'unpublish_news']
    
    def publish_news(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} ta yangilik nashr qilindi.')
    publish_news.short_description = 'Nashr qilish'
    
    def unpublish_news(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} ta yangilik nashrdan chiqarildi.')
    unpublish_news.short_description = 'Nashrdan chiqarish'


# ============== CONTACT MESSAGE ADMIN ==============
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'get_subject_display', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    ordering = ['-created_at']
    readonly_fields = ['name', 'email', 'subject', 'message', 'created_at']
    
    fieldsets = (
        ('Yuboruvchi malumotlari', {
            'fields': ('name', 'email', 'created_at')
        }),
        ('Xabar', {
            'fields': ('subject', 'message', 'is_read')
        }),
    )
    
    list_per_page = 25
    
    def get_subject_display(self, obj):
        return obj.subject if obj.subject else '-'
    get_subject_display.short_description = 'Mavzu'
    
    def has_add_permission(self, request):
        return False
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} ta xabar oqilgan deb belgilandi.')
    mark_as_read.short_description = 'Oqilgan deb belgilash'
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} ta xabar oqilmagan deb belgilandi.')
    mark_as_unread.short_description = 'Oqilmagan deb belgilash'


# ============== ADMIN SITE CUSTOMIZATION ==============
admin.site.site_header = "Ta'lim Tizimi Boshqaruv Paneli"
admin.site.site_title = "Ta'lim Tizimi Admin"
admin.site.index_title = "Boshqaruv panelga xush kelibsiz"