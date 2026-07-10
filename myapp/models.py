from django.db import models
from django.utils.safestring import mark_safe
# Create your models here.

class Login(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100, default="admin@123")
    phone = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return self.name

class Contact_detail(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=30)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], blank=True, null=True)
    address = models.TextField(null=True, blank=True)
    adhar_number = models.CharField(max_length=20, null=True, blank=True)
    nationality = models.CharField(max_length=50, null=True, blank=True)
    emergency_contact = models.CharField(max_length=100, null=True, blank=True)
    profile_image = models.ImageField(upload_to='user_profiles/', null=True, blank=True)

    def user_image(self):
        return mark_safe('<img src = "{}" width = "100">'.format(self.profile_image.url))
    user_image.allow_tags = True

    def __str__(self):
        return f"{self.user.name}'s Profile"


class Room(models.Model):
    # cat_id=models.ForeignKey(category,on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField()
    capacity = models.PositiveIntegerField()  # The number of people the room can accommodate
    price_per_hour = models.FloatField()  # Price per hour to book the room
    is_available = models.BooleanField(default=True)  # Room availability status
    image = models.ImageField(upload_to='rooms/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class gallery(models.Model):
    room_id = models.ForeignKey(Room, on_delete=models.CASCADE,null=True)
    g_image = models.ImageField(upload_to='photos')

    def admin_photo(self):
        return mark_safe('<img src="{}" width="100"/>'.format(self.g_image.url))


class Package(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    duration = models.PositiveIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    image1 = models.ImageField(upload_to='gallery', blank=True)
    is_available = models.BooleanField(default=True)  # Room availability status

    def pic(self):
        return mark_safe(" ".join([f'<img src="{img.g_image.url}" width="100">' for img in self.image1.all()]))

    def __str__(self):
        return self.name


class Feedback(models.Model):
    user = models.ForeignKey('Login', on_delete=models.CASCADE, default="")
    ratings = models.IntegerField()
    comment = models.CharField(max_length=300, default="")
    timestamp = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Feedback from {self.user.name}"

class Booking(models.Model):
    PAYMENT_MODE_CHOICES = [
        ('online', 'Online Payment'),
        ('offline', 'Offline Payment'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('canceled', 'Canceled'),
        ('paid', 'Paid'),
        ('not paid', 'Not Paid'),
    ]
    user = models.ForeignKey(Login, on_delete=models.CASCADE, null=True, blank=True)
    travel_date = models.DateField(null=True, blank=True)
    number_of_person = models.PositiveIntegerField(default=1)  # Number of people traveling
    contact_number = models.CharField(max_length=15, blank=True, null=True)  # User's contact number
    package = models.ForeignKey(Package, on_delete=models.CASCADE, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_MODE_CHOICES)  # Payment mode
    razorpay_order_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    offline_reference = models.CharField(max_length=255, blank=True, null=True)  # Reference number for offline payment
    offline_remarks = models.TextField(blank=True, null=True)  # Optional remarks for offline payments
    address = models.TextField(blank=True, null=True)  # Optional remarks for offline payments
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name}"

class Booking_room(models.Model):
    PAYMENT_MODE_CHOICES = [
        ('online', 'Online Payment'),
        ('offline', 'Offline Payment'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('canceled', 'Canceled'),
        ('paid', 'Paid'),
        ('not paid', 'Not Paid'),
    ]
    user = models.ForeignKey(Login, on_delete=models.CASCADE, null=True, blank=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)  # New field for travel date
    end_date = models.DateField(null=True, blank=True)  # New field for travel date
    number_of_travellers = models.PositiveIntegerField(null=True, blank=True)  # New field for number of travellers
    contact_number = models.CharField(max_length=15, null=True, blank=True)  # New field for contact number
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_MODE_CHOICES)  # Payment mode
    razorpay_order_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=255, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    offline_reference = models.CharField(max_length=255, blank=True, null=True)  # Reference number for offline payment
    offline_remarks = models.TextField(blank=True, null=True)  # Optional remarks for offline payments
    address = models.TextField(blank=True, null=True)  # Optional remarks for offline payments
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name}"
