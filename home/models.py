from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid


# ============== CUSTOM USER MODEL ==============
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('teacher', 'Oqituvchi'),
        ('student', 'Talaba'),
        ('admin', 'Administrator'),
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name="Rol"
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="Telefon raqami"
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name="Profil rasmi"
    )
    bio = models.TextField(
        blank=True,
        null=True,
        verbose_name="Biografiya"
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name="Tugilgan sanasi"
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name="Tasdiqlangan"
    )
    
    # Fix for groups and permissions clash
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name="customuser_set",
        related_query_name="customuser",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="customuser_set",
        related_query_name="customuser",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ['-created_at']

    def __str__(self):
        full_name = self.get_full_name()
        display_name = full_name if full_name else self.username
        return f"{display_name} ({self.get_role_display()})"

    def is_teacher(self):
        return self.role == 'teacher'

    def is_student(self):
        return self.role == 'student'

    def is_admin_role(self):
        return self.role == 'admin' or self.is_superuser


# ============== TEACHER MODEL ==============
class Teacher(models.Model):
    DEGREE_CHOICES = (
        ('bachelor', 'Bakalavr'),
        ('master', 'Magistr'),
        ('phd', 'Fan nomzodi'),
        ('doctor', 'Fan doktori'),
        ('professor', 'Professor'),
    )
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        verbose_name="Foydalanuvchi"
    )
    degree = models.CharField(
        max_length=20,
        choices=DEGREE_CHOICES,
        default='bachelor',
        verbose_name="Ilmiy daraja"
    )
    specialization = models.CharField(
        max_length=200,
        verbose_name="Mutaxassislik",
        blank=True,
        null=True
    )
    years_of_experience = models.PositiveIntegerField(
        default=0,
        verbose_name="Ish staji (yil)"
    )
    rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name="Reyting"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Oqituvchi"
        verbose_name_plural = "Oqituvchilar"
        ordering = ['-rating', '-years_of_experience']

    def __str__(self):
        full_name = self.user.get_full_name()
        display_name = full_name if full_name else self.user.username
        return display_name


# ============== STUDENT MODEL ==============
class Student(models.Model):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='student_profile',
        verbose_name="Foydalanuvchi"
    )
    student_id = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        verbose_name="Talaba ID"
    )
    gpa = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name="GPA"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Talaba"
        verbose_name_plural = "Talabalar"
        ordering = ['-created_at']

    def __str__(self):
        full_name = self.user.get_full_name()
        display_name = full_name if full_name else self.user.username
        return f"{display_name} - {self.student_id}"

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = f"STU-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


# ============== SUBJECT (FAN) MODEL ==============
class Subject(models.Model):
    name = models.CharField(
        max_length=300,
        verbose_name="Fan nomi"
    )
    slug = models.SlugField(
        max_length=300,
        unique=True,
        blank=True,
        verbose_name="Slug"
    )
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Fan kodi"
    )
    description = models.TextField(
        verbose_name="Tavsif",
        blank=True,
        null=True
    )
    short_description = models.CharField(
        max_length=500,
        verbose_name="Qisqa tavsif",
        blank=True,
        null=True
    )
    image = models.ImageField(
        upload_to='subjects/',
        blank=True,
        null=True,
        verbose_name="Fan rasmi"
    )
    # Bir nechta oqituvchilar
    teachers = models.ManyToManyField(
        Teacher,
        related_name='subjects',
        verbose_name="Oqituvchilar",
        blank=True
    )
    credits = models.PositiveIntegerField(
        default=3,
        verbose_name="Kredit"
    )
    hours = models.PositiveIntegerField(
        default=54,
        verbose_name="Soat"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    views_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Korishlar soni"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fan"
        verbose_name_plural = "Fanlar"
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
            original_slug = self.slug
            counter = 1
            while Subject.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('subject_detail', kwargs={'slug': self.slug})

    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])


# ============== LESSON (MAVZU) MODEL ==============
class Lesson(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='lessons',
        verbose_name="Fan"
    )
    title = models.CharField(
        max_length=300,
        verbose_name="Mavzu nomi"
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Tartib raqami"
    )
    content = models.TextField(
        verbose_name="Mazmun",
        blank=True,
        null=True
    )
    video_url = models.URLField(
        verbose_name="Video havola (YouTube)",
        blank=True,
        null=True
    )
    file = models.FileField(
        upload_to='lessons/',
        blank=True,
        null=True,
        verbose_name="Fayl (PDF, PPT)"
    )
    duration_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name="Davomiyligi (daqiqa)"
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name="Nashr qilingan"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mavzu"
        verbose_name_plural = "Mavzular"
        ordering = ['subject', 'order']

    def __str__(self):
        return f"{self.subject.name} - {self.title}"


# ============== TEST MODEL ==============
class Test(models.Model):
    DIFFICULTY_CHOICES = (
        ('easy', 'Oson'),
        ('medium', 'Orta'),
        ('hard', 'Qiyin'),
    )
    
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='tests',
        verbose_name="Fan"
    )
    title = models.CharField(
        max_length=300,
        verbose_name="Test nomi"
    )
    description = models.TextField(
        verbose_name="Tavsif",
        blank=True,
        null=True
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='medium',
        verbose_name="Qiyinlik darajasi"
    )
    duration_minutes = models.PositiveIntegerField(
        default=60,
        verbose_name="Vaqt (daqiqa)"
    )
    passing_score = models.PositiveIntegerField(
        default=60,
        verbose_name="Otish bali (%)"
    )
    is_published = models.BooleanField(
        default=False,
        verbose_name="Nashr qilingan"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Test"
        verbose_name_plural = "Testlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject.name} - {self.title}"

    def get_questions_count(self):
        return self.questions.count()


# ============== QUESTION MODEL ==============
class Question(models.Model):
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name="Test"
    )
    text = models.TextField(
        verbose_name="Savol matni"
    )
    image = models.ImageField(
        upload_to='questions/',
        blank=True,
        null=True,
        verbose_name="Rasm"
    )
    points = models.PositiveIntegerField(
        default=1,
        verbose_name="Ball"
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Tartib"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"
        ordering = ['test', 'order']

    def __str__(self):
        return f"{self.test.title} - Savol {self.order}"


# ============== ANSWER MODEL ==============
class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name="Savol"
    )
    text = models.CharField(
        max_length=500,
        verbose_name="Javob matni"
    )
    is_correct = models.BooleanField(
        default=False,
        verbose_name="Togri javob"
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Tartib"
    )

    class Meta:
        verbose_name = "Javob"
        verbose_name_plural = "Javoblar"
        ordering = ['question', 'order']

    def __str__(self):
        return self.text


# ============== TEST RESULT MODEL ==============
class TestResult(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='test_results',
        verbose_name="Talaba"
    )
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name='results',
        verbose_name="Test"
    )
    score = models.FloatField(
        verbose_name="Ball",
        default=0
    )
    total_questions = models.PositiveIntegerField(
        verbose_name="Jami savollar"
    )
    correct_answers = models.PositiveIntegerField(
        verbose_name="Togri javoblar"
    )
    percentage = models.FloatField(
        verbose_name="Foiz",
        default=0
    )
    is_passed = models.BooleanField(
        default=False,
        verbose_name="Otgan"
    )
    time_spent_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name="Sarflangan vaqt (daqiqa)"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Test natijasi"
        verbose_name_plural = "Test natijalari"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.user.username} - {self.test.title} - {self.percentage}%"


# ============== NEWS/EVENTS MODEL ==============
class News(models.Model):
    CATEGORY_CHOICES = (
        ('news', 'Yangilik'),
        ('event', 'Tadbir'),
        ('announcement', 'Elon'),
    )
    
    title = models.CharField(max_length=300, verbose_name="Sarlavha")
    slug = models.SlugField(max_length=300, unique=True, blank=True, verbose_name="Slug")
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='news',
        verbose_name="Kategoriya"
    )
    content = models.TextField(verbose_name="Mazmun")
    short_description = models.TextField(
        max_length=500,
        verbose_name="Qisqa tavsif",
        null=True,
        blank=True
    )
    image = models.ImageField(
        upload_to='news/',
        blank=True,
        null=True,
        verbose_name="Rasm"
    )
    date = models.DateField(verbose_name="Sana", null=True, blank=True)
    is_published = models.BooleanField(default=True, verbose_name="Nashr qilingan")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Korishlar soni")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ozgartirilgan")

    class Meta:
        verbose_name = "Yangilik/Tadbir"
        verbose_name_plural = "Yangiliklar/Tadbirlar"
        ordering = ['-date', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
            original_slug = self.slug
            counter = 1
            while News.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])


# ============== CONTACT MESSAGE MODEL ==============
class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name="Ism")
    email = models.EmailField(verbose_name="Email")
    subject = models.CharField(max_length=200, verbose_name="Mavzu", null=True, blank=True)
    message = models.TextField(verbose_name="Xabar")
    is_read = models.BooleanField(default=False, verbose_name="Oqilgan")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yuborilgan vaqt")

    class Meta:
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject or 'Xabar'}"


# ============== SIGNALS ==============
@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """User yaratilganda Teacher yoki Student profili yaratish"""
    if created:
        if instance.role == 'teacher':
            if not hasattr(instance, 'teacher_profile'):
                Teacher.objects.create(user=instance)
        elif instance.role == 'student':
            if not hasattr(instance, 'student_profile'):
                student = Student(user=instance)
                if not student.student_id:
                    student.student_id = f"STU-{uuid.uuid4().hex[:8].upper()}"
                student.save()