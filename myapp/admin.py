from django.contrib import admin
from .models import *
from django.contrib import admin
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from .models import Booking
from django.contrib import admin
from django.contrib.auth.models import Group




admin.site.unregister(Group)

# Register your models here.

def generate_pdf(modeladmin, request, queryset):
    """
    Generates a PDF report for selected bookings in Django Admin.
    """
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="booking_report.pdf"'

    # Create a PDF canvas
    pdf = canvas.Canvas(response, pagesize=A4)
    pdf.setTitle("Booking Report")

    y_position = 800  # Initial Y position

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(200, y_position, "Booking Report")
    y_position -= 40

    pdf.setFont("Helvetica", 12)

    for booking in queryset:
        if y_position < 100:  # Check for page overflow
            pdf.showPage()  # Create a new page
            pdf.setFont("Helvetica", 12)
            y_position = 800  # Reset Y position

        pdf.drawString(50, y_position, f"Booking ID: {booking.id}")
        pdf.drawString(50, y_position - 20, f"User: {booking.user.name if booking.user else 'N/A'}")
        pdf.drawString(50, y_position - 40, f"Package: {booking.package.name if booking.package else 'N/A'}")
        pdf.drawString(50, y_position - 80, f"Total Price: ₹{booking.total_price}")
        pdf.drawString(50, y_position - 100, f"Payment Mode: {booking.get_payment_mode_display()}")
        pdf.drawString(50, y_position - 120, f"Status: {booking.get_status_display()}")
        pdf.drawString(50, y_position - 140, f"Address: {booking.address if booking.address else 'N/A'}")
        pdf.drawString(50, y_position - 160, f"Created At: {booking.created_at.strftime('%Y-%m-%d %H:%M:%S')}")

        pdf.line(50, y_position - 170, 550, y_position - 170)  # Line separator
        y_position -= 190  # Move to next booking entry

    pdf.showPage()
    pdf.save()

    return response

generate_pdf.short_description = "Download PDF Report"

# Register the Booking model with the PDF action
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'travel_date','number_of_person','contact_number','package', 'total_price', 'payment_mode', 'status', 'created_at')
    actions = [generate_pdf]  # Add the action to Admin


def generate_booking_room_pdf(modeladmin, request, queryset):
    """
    Generates a PDF report for selected room bookings in Django Admin.
    """
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="booking_room_report.pdf"'

    # Create a PDF canvas
    pdf = canvas.Canvas(response, pagesize=A4)
    pdf.setTitle("Room Booking Report")

    y_position = 800  # Initial Y position

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(200, y_position, "Room Booking Report")
    y_position -= 40

    pdf.setFont("Helvetica", 12)

    for booking in queryset:
        if y_position < 100:  # Check for page overflow
            pdf.showPage()  # Create a new page
            pdf.setFont("Helvetica", 12)
            y_position = 800  # Reset Y position

        pdf.drawString(50, y_position, f"Booking ID: {booking.id}")
        pdf.drawString(50, y_position - 20, f"User: {booking.user.name if booking.user else 'N/A'}")
        pdf.drawString(50, y_position - 40, f"Room: {booking.room.name if booking.room else 'N/A'}")
        pdf.drawString(50, y_position - 60, f"Total Price: ₹{booking.total_price}")
        pdf.drawString(50, y_position - 80, f"Payment Mode: {booking.get_payment_mode_display()}")
        pdf.drawString(50, y_position - 100, f"Status: {booking.get_status_display()}")
        pdf.drawString(50, y_position - 140, f"Created At: {booking.created_at.strftime('%Y-%m-%d %H:%M:%S')}")

        pdf.line(50, y_position - 150, 550, y_position - 150)  # Line separator
        y_position -= 170  # Move to next booking entry

    pdf.showPage()
    pdf.save()

    return response

generate_booking_room_pdf.short_description = "Download Room Booking PDF"

# Register the Booking_room model with the PDF action
@admin.register(Booking_room)
class BookingRoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'room', 'start_date','number_of_travellers','contact_number','total_price', 'payment_mode', 'status', 'created_at')
    actions = [generate_booking_room_pdf]  # Add the action to Admin


@admin.register(Login)
class LoginAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'password', 'phone')
    search_fields = ('name', 'email')

@admin.register(Contact_detail)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'message', 'timestamp')

@admin.register(UserProfile)
class UserAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_of_birth','gender','address', 'adhar_number', 'nationality',"emergency_contact",'user_image')



@admin.register(gallery)
class galleryAdmin(admin.ModelAdmin):
    list_display = ['admin_photo']

@admin.register(Package)
class packageAdmin(admin.ModelAdmin):
    list_display = ('name', 'price','description','duration', 'start_date','end_date')

    # def package_images(self, obj):
    #     return mark_safe(" ".join([f'<img src="{img.g_image.url}" width="50">' for img in
    #                                obj.image1.all()])) if obj.image1.exists() else "(No Images)"
    #
    # package_images.short_description = "Package Images"


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user','ratings','comment','timestamp')

@admin.register(Room)

class RoomAdmin(admin.ModelAdmin):
    list_display = ('id','name', 'capacity', 'price_per_hour', 'is_available', 'created_at')


