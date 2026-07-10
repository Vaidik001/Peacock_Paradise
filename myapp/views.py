from django.http import HttpResponseBadRequest
from django.shortcuts import render,redirect, get_object_or_404
from .models import *
from django.contrib import messages

# Create your views here.

def checksession(request):
    uid = request.session.get('log_id')

    if not uid:
        return None

    try:
        userdata = Login.objects.get(id=uid)

        # Try to fetch UserProfile
        try:
            profile = UserProfile.objects.get(user=userdata)
        except UserProfile.DoesNotExist:
            profile = None

        context = {
            'userdata': userdata,
            'profile': profile,

        }
        return context

    except Login.DoesNotExist:
        return None


def index(request):
    context = checksession(request)
    if context is None:
        context = {}
    categories = Room.objects.prefetch_related('gallery_set').all()

    context['alldepartments'] = categories

    return render(request,'index.html',context)

def about(request):
    context = checksession(request)
    return render(request,'about.html',context)

def contact(request):
    context = checksession(request)
    if request.method == "POST":
        Name = request.POST.get('name_contact')
        Email = request.POST.get('email_contact')
        Subject = request.POST.get('subject')
        Message = request.POST.get('message_contact')

        if Contact_detail.objects.filter(email=Email).exists():
            messages.error(request, 'You have already filled out contact details.')
            return redirect('contact')  # Assuming you have a URL pattern named 'contact1'
        else:
            contactdata = Contact_detail(name=Name, email=Email, subject=Subject, message=Message)
            contactdata.save()
            messages.success(request, 'Your contact details have been saved.')
            return redirect('index')  # Ensure 'index' is the name of your URL pattern or view function

    return render(request,'contact.html', context)

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')

        # Create a new Login object
        new_user = Login(name=name, email=email, password=password, phone=phone)

        new_user.save()
        messages.success(request, 'Data inserted successfully. You can login now.')

        # Redirect to a success page
        return redirect('index')
    return render(request,'register.html')

def login(request):
    if request.method == "POST":
        Email1 = request.POST['email2']
        Password1 = request.POST['password2']
        try:
            user = Login.objects.get(email=Email1, password=Password1)

        except Login.DoesNotExist:
            user = None

        if user is not None:
            request.session['log_id'] = user.id
            request.session.save()
            messages.success(request, 'Login successful...')
            return redirect('/')
        else:
            messages.error(request, 'Invalid Email Id and Password. Please try again.')
            return redirect('/login')
    return render(request,'login.html')

def logout(request):
    try:
        del request.session['log_id']
        messages.success(request,'your logout successfully.')
        return redirect('/')
    except:
        pass
    return render(request,'index.html')

def adduser(request):
    context = checksession(request)
    uid = request.session['log_id']
    if request.method == "POST":
        Address = request.POST.get('address')
        Profile_image = request.FILES.get('profile_image')
        Dob = request.POST.get('date_of_birth')
        Gender = request.POST.get('gender')
        Pass_number = request.POST.get('passport_number')
        Nat = request.POST.get('nationality')
        e_contact = request.POST.get('emergency_contact')

        userdata = UserProfile(user=Login(id=uid), address=Address, profile_image=Profile_image,
                               date_of_birth=Dob, gender=Gender,adhar_number=Pass_number,nationality=Nat,emergency_contact=e_contact)
        userdata.save()
        messages.success(request, 'your profile data is saved.')
        return redirect(index)

    return render(request,'adduser.html',context)

def showuser(request):
    uid = request.session['log_id']
    context = checksession(request)
    alldetail = UserProfile.objects.get(user=Login(id=uid))
    context.update({'user_profile': alldetail})
    return render(request,'showuser.html', context)

def editprofile(request):
    context = checksession(request)
    uid = request.session['log_id']
    edituser = UserProfile.objects.get(user=Login(id=uid))
    context.update({
        'data': edituser,
    })
    return render(request,'edituser.html',context)

def update(request):
    context = checksession(request)
    uid = request.session['log_id']
    if request.method == "POST":
        Address = request.POST.get('address1')
        Dob = request.POST.get('date_of_birth1')
        Gender = request.POST.get('Gender1')
        pass1 = request.POST.get('passport_number1')
        nat1 = request.POST.get('nationality1')
        preferred = request.POST.get('preferred_travel_mode1')
        emergency = request.POST.get('emergency_contact1')
        object = UserProfile.objects.get(user=uid)
        object.address=Address
        object.date_of_birth=Dob
        object.gender=Gender
        object.passport_number=pass1
        object.nationality=nat1
        object.preferred_travel_mode=preferred
        object.emergency_contact=emergency

        if 'images1' in request.FILES:
            file = request.FILES['images1']
            object.profile_image = file
        object.save()
        messages.success(request, 'your profile has been completed..')

        return redirect('/showuser')
    return render(request,'edituser.html',context)

def showpackage(request):
    context = checksession(request)
    if context is None:
        context = {}
    allpackages = Package.objects.all()
    context['allpackages'] = allpackages

    return render(request,'rooms-grid.html', context)


def showrooms(request):
    context = checksession(request)
    if context is None:
        context = {}
    allrooms= Room.objects.all()
    context['allrooms'] = allrooms
    return render(request,'rooms-list.html', context)


import razorpay
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib import messages

def package_booking(request, booking_id):
    context = checksession(request)
    uid = request.session['log_id']
    packages = get_object_or_404(Package, id=booking_id)

    if request.method == "POST":
        # Retrieve form data
        payment_mode = request.POST.get('payment_mode')
        travel_date = request.POST.get('travel_date')
        num_travelers = request.POST.get('num_travelers')
        contact_number = request.POST.get('contact_number')

        total_price = packages.price * int(num_travelers)  # Update price based on number of travelers

        if payment_mode == "online":
            # Razorpay Payment Logic
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_SECRET_KEY))
            amount = int(total_price * 100)  # Convert to paisa
            try:
                razorpay_order = client.order.create({
                    "amount": amount,
                    "currency": "INR",
                    "receipt": f"order_{uid}",
                    "payment_capture": 1,
                })
                razorpay_order_id = razorpay_order['id']

                # Create booking for online payment
                booking = Booking.objects.create(
                    user=Login(id=uid),
                    package=packages,
                    total_price=total_price,
                    razorpay_order_id=razorpay_order_id,
                    payment_mode='online',
                    status='pending',
                    travel_date=travel_date,
                    number_of_person=num_travelers,
                    contact_number=contact_number
                )

                # Pass Razorpay payment details to template
                context.update({
                    'razorpay_payment': {
                        'amount': amount,
                        'order_id': razorpay_order_id,
                        'key': settings.RAZORPAY_KEY_ID,
                    },
                    'packagedetail': packages,
                    'total_price': total_price,
                })
                return render(request, 'room-single.html', context)

            except razorpay.errors.BadRequestError as e:
                messages.error(request, f'BadRequestError: {str(e)}')
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')

        elif payment_mode == "offline":
            # Offline Payment Logic
            address = request.POST.get("address")
            reference = request.POST.get("reference")
            remark = request.POST.get("remark")

            booking = Booking.objects.create(
                user=Login(id=uid),
                package=packages,
                total_price=total_price,
                address=address,
                offline_reference=reference,
                offline_remarks=remark,
                payment_mode='offline',
                status='pending',
                travel_date=travel_date,
                number_of_person=num_travelers,
                contact_number=contact_number
            )
            messages.success(request, "Offline payment details submitted successfully.")
            return redirect('index')

        else:
            messages.error(request, "Invalid payment mode selected.")

    context.update({
        'packagedetail': packages,
    })
    return render(request, 'room-single.html', context)


from django.core.mail import send_mail

def pay_status(request):
    response = request.POST
    params_dict = {
        'razorpay_order_id': response['razorpay_order_id'],
        'razorpay_payment_id': response['razorpay_payment_id'],
        'razorpay_signature': response['razorpay_signature'],
    }

    client = razorpay.Client(
        auth=('rzp_test_VQhEfe2NCXbbwI', '2ibreCYL78DA3kjOhobCvz0f')
    )

    try:
        # Verify the payment signature
        client.utility.verify_payment_signature(params_dict)

        # Get the order based on the Razorpay order ID
        order = Booking.objects.get(razorpay_order_id=response['razorpay_order_id'])

        # Update the Razorpay payment ID and signature in the order
        order.razorpay_payment_id = response['razorpay_payment_id']
        order.razorpay_signature = response['razorpay_signature']

        # Set the status to 'paid' if payment is successful
        order.status = 'paid'
        order.save()

        # Send a confirmation email
        subject = 'Payment Successful'
        message = f"Dear {order.user.name},\n\n" \
                  f"Your payment for Order ID {order.id} has been successfully processed. Thank you for choosing us!\n\n" \
                  f"Best regards,\nYour Team"
        sender_email = 'dpoza8125@gmail.com'  # Replace with your sender email address
        recipient_email = [order.user.email]

        send_mail(subject, message, sender_email, recipient_email, fail_silently=False)

        return render(request, 'success.html', {'status': True})

    except razorpay.errors.SignatureVerificationError:
        # Handle signature verification errors
        print("Signature verification failed.")
        return render(request, 'success.html', {'status': False})

    except Exception as e:
        # Handle other exceptions
        print(f"Error occurred: {str(e)}")
        return render(request, 'success.html', {'status': False})



from datetime import datetime

def room_booking(request, room_id):
    context = checksession(request)
    uid = request.session['log_id']

    rooms = get_object_or_404(Room, id=room_id)
    allimage = gallery.objects.filter(room_id=rooms)
    if request.method == "POST":
        # Retrieve payment mode
        payment_mode = request.POST.get('payment_mode')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        num_travelers = request.POST.get('num_travelers')
        # Room ni capacity ni checking
        if int(num_travelers) > rooms.capacity:
            messages.error(request, f"Only {rooms.capacity} travelers are allowed for this room.")
            context.update({
                'roomdata': rooms,
                'allimage': allimage,
            })
            return render(request, 'roomsingle.html', context)
        contact_number = request.POST.get('contact_number')

        # Date parsing and validation
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            return HttpResponseBadRequest("Invalid date format.")

        if start >= end:
            return HttpResponseBadRequest("End date must be after start date.")

        # Calculate duration in days
        num_days = (end - start).days

        # Assuming price_per_hour is for a 24-hour stay, or change to price_per_day
        total_price = int(num_days) * rooms.price_per_hour


        if payment_mode == "online":
            # Razorpay Payment Logic
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_SECRET_KEY))
            amount = int(total_price * 100)  # Convert to paisa
            try:
                razorpay_order = client.order.create({
                    "amount": amount,
                    "currency": "INR",
                    "receipt": f"order_{uid}",
                    "payment_capture": 1,
                })
                razorpay_order_id = razorpay_order['id']

                # Create booking for online payment
                booking = Booking_room.objects.create(
                    user=Login(id=uid),
                    room=rooms,
                    total_price=total_price,
                    razorpay_order_id=razorpay_order_id,
                    payment_mode='online',
                    status='pending',
                    start_date=start_date,
                    end_date=end_date,
                    number_of_travellers=num_travelers,
                    contact_number=contact_number
                )

                # Pass Razorpay payment details to template
                context.update({
                    'razorpay_payment': {
                        'amount': amount,
                        'order_id': razorpay_order_id,
                        'key': settings.RAZORPAY_KEY_ID,
                    },
                    'roomdata': rooms,
                    'total_price': total_price,
                })
                return render(request, 'roomsingle.html', context)

            except razorpay.errors.BadRequestError as e:
                messages.error(request, f'BadRequestError: {str(e)}')
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')

        elif payment_mode == "offline":
            # Offline Payment Logic
            address = request.POST.get("address")
            reference = request.POST.get("reference")
            remark = request.POST.get("remark")

            booking = Booking_room.objects.create(
                user=Login(id=uid),
                room=rooms,
                total_price=total_price,
                address=address,
                offline_reference=reference,
                offline_remarks=remark,
                payment_mode='offline',
                status='pending',
                start_date=start_date,
                end_date=end_date,
                number_of_travellers=num_travelers,
                contact_number=contact_number
            )
            messages.success(request, "Offline payment details submitted successfully.")
            return redirect('index')

        else:
            messages.error(request, "Invalid payment mode selected.")

    context.update({
        'roomdata': rooms,
        'allimage': allimage

    })
    return render(request, 'roomsingle.html', context)


def pay_success(request):
    response = request.POST
    params_dict = {
        'razorpay_order_id': response['razorpay_order_id'],
        'razorpay_payment_id': response['razorpay_payment_id'],
        'razorpay_signature': response['razorpay_signature'],
    }

    client = razorpay.Client(
        auth=('rzp_test_VQhEfe2NCXbbwI', '2ibreCYL78DA3kjOhobCvz0f')
    )

    try:
        # Verify the payment signature
        client.utility.verify_payment_signature(params_dict)

        # Get the order based on the Razorpay order ID
        order = Booking_room.objects.get(razorpay_order_id=response['razorpay_order_id'])

        # Update the Razorpay payment ID and signature in the order
        order.razorpay_payment_id = response['razorpay_payment_id']
        order.razorpay_signature = response['razorpay_signature']

        # Set the status to 'paid' if payment is successful
        order.status = 'paid'
        order.save()

        # Send a confirmation email
        subject = 'Payment Successful'
        message = f"Dear {order.user.name},\n\n" \
                  f"Your payment for Order ID {order.id} has been successfully processed. Thank you for choosing us!\n\n" \
                  f"Best regards,\nYour Team"
        sender_email = 'dpoza8125@gmail.com'  # Replace with your sender email address
        recipient_email = [order.user.email]

        send_mail(subject, message, sender_email, recipient_email, fail_silently=False)

        return render(request, 'success.html', {'status': True})

    except razorpay.errors.SignatureVerificationError:
        # Handle signature verification errors
        print("Signature verification failed.")
        return render(request, 'success.html', {'status': False})

    except Exception as e:
        # Handle other exceptions
        print(f"Error occurred: {str(e)}")
        return render(request, 'success.html', {'status': False})


def showfeedback(request):
    context = checksession(request)
    uid = request.session.get('log_id')  # Ensure user is logged in and has a session

    if request.method == 'POST':
        ratings = request.POST.get('ratings')
        feedback_message = request.POST.get('feedback_message')


        if Feedback.objects.filter(user=uid).exists():
            messages.error(request, 'you have already filled feedback.')
            return redirect('index')

        else:
        # Assuming 'product' is a ForeignKey in the Feedback model pointing to Product
            review = Feedback.objects.create(
                user=Login(id=uid),
                ratings=ratings,
                comment=feedback_message,
            )

        messages.success(request, "Review is submitted")
        return redirect(index)
    return render(request, 'feedback.html', context)

from django.utils import timezone


def find_package(request):

    # Get selected property type if any
    room_id = request.POST.get('category_type')
    roomdata = Room.objects.get(id=room_id)
    rid=roomdata.id
    print(rid)
    try:
        allimage = gallery.objects.filter(room_id=rid)
        print('true')
        context={
            'roomdata':roomdata,
            'allimage':allimage
        }
        return render(request, 'searchroom.html', context)

    except:
        print('false')
        context = {
            'roomdata': roomdata,

        }
        return render(request, 'searchroom.html', context)
    return render(request, 'searchroom.html', context)


def user_bookings(request):
    context = checksession(request)
    uid = request.session['log_id']

    # Fetch all bookings for the user
    allbooking = Booking.objects.filter(user=uid)
    roombooking = Booking_room.objects.filter(user=uid)

    context.update({'allvenue': allbooking, "roombooking" : roombooking})
    return render(request, 'user_booking.html', context)




from django.utils.timezone import now
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from datetime import timedelta
from .models import Booking

def cancel_bookings(request, remove_id):
    booking = get_object_or_404(Booking, id=remove_id)

    if booking.travel_date:
        # Calculate the time difference between the current time and the travel date
        time_difference = booking.travel_date - now().date()

        if time_difference >= timedelta(days=2):  # At least 48 hours before travel date
            booking.delete()
            messages.success(request, "Booking canceled successfully.")
        else:
            messages.error(request, "Cancellation is only allowed at least 48 hours before the travel date.")
    else:
        messages.error(request, "Travel date is not set for this booking.")

    return redirect('index')


def cancel_room_bookings(request, remove_id):
    booking = get_object_or_404(Booking_room, id=remove_id)

    if booking.start_date:
        # Calculate the time difference between the current time and the travel date
        time_difference = booking.start_date - now().date()

        if time_difference >= timedelta(days=2):  # At least 48 hours before travel date
            booking.delete()
            messages.success(request, "Booking canceled successfully.")
        else:
            messages.error(request, "Cancellation is only allowed at least 48 hours before the travel date.")
    else:
        messages.error(request, "Booking date is not set for this booking.")

    return redirect('index')


def forgotpwd(request):
    return render(request, "forgotpassword.html")


def forgotpassword(request):
    if request.method == 'POST':
        username = request.POST.get('email')
        try:
            user = Login.objects.get(email=username)

        except Login.DoesNotExist:
            user = None

        if user is not None:
            #################### Password Generation ##########################
            import random
            letters = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's',
                       't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L',
                       'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
            numbers = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
            symbols = ['!', '#', '$', '%', '&', '(', ')', '*', '+']

            nr_letters = 6
            nr_symbols = 1
            nr_numbers = 3
            password_list = []

            for char in range(1, nr_letters + 1):
                password_list.append(random.choice(letters))

            for char in range(1, nr_symbols + 1):
                password_list += random.choice(symbols)

            for char in range(1, nr_numbers + 1):
                password_list += random.choice(numbers)

            print(password_list)
            random.shuffle(password_list)
            print(password_list)

            password = ""  #we will get final password in this var.
            for char in password_list:
                password += char

            ##############################################################


            msg = "hello here it is your new password  "+password   #this variable will be passed as message in mail

            ############ code for sending mail ########################

            from django.core.mail import send_mail

            send_mail(
                'Your New Password',
                msg,
                '',
                [username],
                fail_silently=False,
            )

            #now update the password in model
            cuser = Login.objects.get(email=username)
            cuser.password = password
            cuser.save(update_fields=['password'])

            print('Mail sent')
            messages.info(request, 'mail is sent successfully to your registered email')
            return redirect(index)
        else:
            messages.info(request, 'This account does not exist')
    return redirect(index)
