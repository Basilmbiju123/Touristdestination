from django.shortcuts import render,redirect
from .models import tbl_user,tbl_feedback,tbl_destination,Payment,tbl_order,tbl_destination_images,tbl_nearby_places,tbl_package,tbl_favourite,tbl_hotel,tbl_hotel_image,tbl_place_image
from django.http import HttpResponseRedirect
from datetime import datetime



# Create your views here.
def home(request):
    return render(request,'home.html')


def reg(request):

    message=""
    message_type=""

    if request.method=="POST":

        name=request.POST.get('name')
        email=request.POST.get('email')
        phone=request.POST.get('phone')
        password=request.POST.get('password')

        if tbl_user.objects.filter(email=email).exists():

            message="Email already registered!"
            message_type="danger"

        else:

            tbl_user.objects.create(
                name=name,
                email=email,
                phone=phone,
                password=password,
                user_role='user',
                status='active'
            )

            message="Registration Successful!"
            message_type="success"

    return render(request,'registration.html',{'message':message,'type':message_type})


def login(request):
    message = ""
    message_type = ""

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        if not email or not password:
            message = "Email and Password are required!"
            message_type = "danger"

        else:
            # First check if user exists (any status)
            user = tbl_user.objects.filter(
                email=email,
                password=password,
                user_role='user'
            ).first()

            admin = tbl_user.objects.filter(
                email=email,
                password=password,
                user_role='admin'
            ).first()

            #  Normal User
            if user:
                if user.status == "active":
                    request.session['id'] = user.id
                    request.session['username'] = user.name
                    return HttpResponseRedirect('/userpage/')
                else:
                    message = "Your account is deactivated by admin."
                    message_type = "danger"

            #  Admin Login
            elif admin:
                request.session['id'] = admin.id
                return render(request, 'Admin/admin.html')

            else:
                message = "Invalid Email or Password!"
                message_type = "danger"

    return render(request, 'login.html', {
        "message": message,
        "message_type": message_type
    })


def logout(request):
    if request.session.has_key('id'):
        del request.session['id']
        return HttpResponseRedirect('/')

def aboutus(request):
       return render(request,'aboutus.html')

def contactus(request):
       return render(request,'contactus.html')
   
#Admin

 
   
def Admin(request):
       return render(request,'Admin/admin.html')


def adddestination(request):
    message = ""

    if request.method == 'POST':

        name = request.POST.get('name')
        district = request.POST.get('district')
        category = request.POST.get('category')
        description = request.POST.get('description')
        location = request.POST.get('location')
        rating = request.POST.get('rating')
        price = request.POST.get('price')
        image = request.FILES.get('image')

        # Convert price
        if price == "" or price is None:
            price = 0
        else:
            price = int(price)

        # Price limit validation
        if price < 0 or price > 500:
            message = "Entry fee must be between 0 and 500"
            return render(request, 'Admin/adddestination.html', {'message': message})

        # Rating limit validation
        if float(rating) < 0 or float(rating) > 5:
            message = "Rating must be between 0 and 5"
            return render(request, 'Admin/adddestination.html', {'message': message})

        # Duplicate destination check
        if tbl_destination.objects.filter(name=name).exists():
            message = "Destination already exists!"
            return render(request, 'Admin/adddestination.html', {'message': message})

        # Save data
        tbl_destination.objects.create(
            name=name,
            district=district,
            category=category,
            location=location,
            rating=rating,
            image=image,
            description=description,
            price=price
        )

        message = "Destination added successfully!"

    return render(request, 'Admin/adddestination.html', {'message': message})

def editdestination(request):
    if request.method=='POST':
       pid=request.POST['productid']
       name=request.POST['name']
       district=request.POST['district']
       category=request.POST['category'] 
       image = request.FILES.get('image')
       data = tbl_destination.objects.get(id=pid)
       if image:
         data.image = image   
         data.save()
       description=request.POST['description']
       price=request.POST['price']
       location=request.POST['location']
       rating=request.POST['rating']
       data=tbl_destination.objects.all().filter(id=pid).update(name=name,location=location,rating=rating,district=district,category=category,description=description,price=price)
       return HttpResponseRedirect('/viewdestination/')  
    else:
       productid=request.GET['id']
       data=tbl_destination.objects.all().filter(id=productid)
       return render(request,'Admin/editdestination.html',{'data':data})
    
def addpackage(request):
    if request.method == "POST":
        packagename = request.POST.get('packagename')
        mainplace = request.POST.get('mainplace')
        description = request.POST.get('description')
        days = request.POST.get('days')
        price = request.POST.get('price')
        image = request.FILES.get('image')

        tbl_package.objects.create(
            package_name=packagename,
            main_place=mainplace,
            description=description,
            days=days,
            price=price,
            image=image
        )

    return render(request, "Admin/addpackage.html")

def viewpackage(request):
    package = tbl_package.objects.all()
    return render(request, 'Admin/viewpackage.html', {'package': package})

def editpackage(request):
    id = request.GET.get('id')
    package = tbl_package.objects.get(id=id)

    if request.method == "POST":
        package.package_name = request.POST.get('packagename')
        package.main_place = request.POST.get('mainplace')
        package.days = request.POST.get('days')
        package.price = request.POST.get('price')
        package.description = request.POST.get('description')

        if request.FILES.get('image'):
            package.image = request.FILES.get('image')

        package.save()
        return HttpResponseRedirect('/viewpackage/')

    return render(request, 'Admin/editpackage.html', {'package': package})

def viewpackageuser(request):
    package = tbl_package.objects.all()
    return render(request, 'Home/viewpackageuser.html', {'package': package})


def addnearby(request):

    packages = tbl_package.objects.all()

    if request.method == "POST":

        package_id = request.POST.get("package")
        package = tbl_package.objects.filter(id=package_id).first()

        if not package:
            return render(request, "Admin/addnearby.html", {
                "packages": packages,
                "error": "Invalid Package"
            })

        #  SAVE NEARBY PLACES
        place_names = request.POST.getlist("place_name[]")
        place_descriptions = request.POST.getlist("place_description[]")

        for i in range(len(place_names)):

            if place_names[i].strip() != "":

                nearby = tbl_nearby_places.objects.create(
                    package=package,
                    place_name=place_names[i],
                    place_description=place_descriptions[i]
                )

                
                images = request.FILES.getlist("place_images[]")

                for img in images:
                    tbl_place_image.objects.create(
                        nearby=nearby,
                        image=img
                    )

        #  SAVE HOTEL 
        hotel_name = request.POST.get("hotel_name")
        phone=request.POST.get('phone')
        room_description = request.POST.get("room_description")

        if hotel_name:

            hotel = tbl_hotel.objects.create(
                package=package,
                phone=phone,
                hotelname=hotel_name,
                roomdescription=room_description
            )

            hotel_images = request.FILES.getlist("hotel_images")

            for img in hotel_images:
                tbl_hotel_image.objects.create(
                    hotel=hotel,
                    image=img
                )

        # Redirect with id
        return redirect(f"/viewnearby/?id={package.id}")

    return render(request, "Admin/addnearby.html", {"packages": packages})


def viewnearby(request):

    places = tbl_nearby_places.objects.all()
    hotels = tbl_hotel.objects.all()

    return render(request, "Admin/viewnearby.html", {
        "places": places,
        "hotels": hotels,
    })

def deletenearby(request):
    if request.method == "POST":
        nearby_id = request.POST.get('id')
        tbl_nearby_places.objects.filter(id=nearby_id).delete()
    return redirect('/viewnearby/')


def deleteplaceimage(request):
    if request.method == "POST":
        image_id = request.POST.get('image_id')
        tbl_place_image.objects.filter(id=image_id).delete()

    return HttpResponseRedirect('/viewnearby/')

def editnearby(request):
    id = request.GET.get('id')

    if not id:
        return HttpResponseRedirect('/viewnearby/')

    place = tbl_nearby_places.objects.filter(id=id).first()

    if not place:
        return HttpResponseRedirect('/viewnearby/')

    packages = tbl_package.objects.all()

    if request.method == "POST":

        place.place_name = request.POST.get('place_name')
        place.place_description = request.POST.get('place_description')

        package_id = request.POST.get('package')
        package = tbl_package.objects.filter(id=package_id).first()

        if package:
            place.package = package

        
        if request.FILES.get('place_image'):
            place.place_image = request.FILES.get('place_image')

        place.save()

    
        images = request.FILES.getlist('images')
        for img in images:
            tbl_place_image.objects.create(
                nearby=place,
                image=img
            )

        return HttpResponseRedirect('/viewnearby/')

    return render(request, 'Admin/editnearby.html', {
        'place': place,
        'packages': packages
    })
def edithotel(request):
    id = request.GET.get('id')

    if not id:
        return HttpResponseRedirect('/viewnearby/')

    hotel = tbl_hotel.objects.filter(id=id).first()

    if not hotel:
        return redirect('/viewnearby/')

    packages = tbl_package.objects.all()

    if request.method == "POST":

        hotel.hotelname = request.POST.get('hotelname')
        hotel.phone = request.POST.get('phone')
        hotel.roomdescription = request.POST.get('roomdescription')

        package_id = request.POST.get('package')
        package = tbl_package.objects.filter(id=package_id).first()

        if package:
            hotel.package = package

        hotel.save()

        # Save new multiple images
        images = request.FILES.getlist('images')
        for img in images:
            tbl_hotel_image.objects.create(
                hotel=hotel,
                image=img
            )

        return HttpResponseRedirect('/viewnearby/')

    return render(request, 'Admin/edithotel.html', {
        'hotel': hotel,
        'packages': packages
    })

def deletehotelimage(request):
    if request.method == "POST":
        image_id = request.POST.get('image_id')
        if image_id:
            tbl_hotel_image.objects.filter(id=image_id).delete()

    return HttpResponseRedirect('/viewnearby/')

def deletehotel(request):
    if request.method == "GET": 
        hotel_id = request.GET.get('id')
        if hotel_id:
            tbl_hotel.objects.filter(id=hotel_id).delete()
    return redirect('/viewnearby/')



def deleteimage(request):
    image_id = request.GET.get('id')

    if image_id:
        image = tbl_destination_images.objects.filter(id=image_id).first()

        if image:
            destination_id = image.destination.id
            image.delete()
            return redirect(f'/uploadgallery/?id={destination_id}')

    # If image not found, just redirect safely
    return redirect('/uploadgallery/')

from django.contrib import messages
def editimage(request):
    imgid = request.GET.get('id')

    # If no id is provided or empty, redirect back with a message
    if not imgid:
        messages.error(request, "No image selected to edit.")
        return redirect('/uploadgallery/')

    try:
        image = tbl_destination_images.objects.get(id=imgid)
    except tbl_destination_images.DoesNotExist:
        messages.error(request, "Image not found.")
        return redirect('/uploadgallery/')

    if request.method == "POST":
        if 'image' in request.FILES:
            image.image = request.FILES['image']
            image.save()
            messages.success(request, "Image updated successfully!")
        else:
            messages.info(request, "No changes made.")
        return redirect('/uploadgallery/')

    return render(request, 'Admin/editimage.html', {'image': image})

    
def viewdestination(request):
    data = tbl_destination.objects.all().order_by('-id')
    return render(request,'Admin/viewdestination.html',{'data':data})

from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .models import tbl_user


# View Users Page
def userdetails(request):
    userdata = tbl_user.objects.all()
    return render(request, "Admin/userdetails.html", {"userdata": userdata})


# Activate User
def active(request):
    if request.method == "POST":
        user_id = request.POST.get('id')

        if user_id:
            user = tbl_user.objects.get(id=user_id)
            user.status = "active"
            user.save()

            # Send Activation Email
            subject = "Account Activated - Travel Destination"
            message = f"""
                    Hello {user.name},

                    Your account has been activated successfully by the admin.

                    You can now login and continue booking your dream destinations.

                    Thank You,
                    Travel Destination Team
                    """

            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )

    return redirect('/userdetails/')


# Deactivate User
def inactive(request):
    if request.method == "POST":
        user_id = request.POST.get('id')

        if user_id:
            user = tbl_user.objects.get(id=user_id)
            user.status = "inactive"
            user.save()

            # Send Deactivation Email
            subject = "Account Deactivated - Travel Destination"
            message = f"""
                    Hello {user.name},

                    Your account has been deactivated by the admin.

                    If you think this is a mistake, please contact our support team.

                    Thank You,
                    Travel Destination Team
                    """

            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )

    return HttpResponseRedirect('/userdetails/')



def deletedestination(request):
    productid=request.GET['id']
    data=tbl_destination.objects.filter(id=productid)
    data.delete()
    return HttpResponseRedirect('/viewdestination/')



def viewbookings(request):
    # Optional: restrict to staff/admin
   
    # Fetch all orders, newest first
    bookings = tbl_order.objects.select_related('user').all().order_by('-payment_date')

    return render(request, 'Admin/viewbookings.html', {'bookings': bookings})

def viewfeedback(request):

    feedbacks = tbl_feedback.objects.all().order_by('created_at')

    return render(request, "Admin/viewfeedback.html", {
        "feedbacks": feedbacks
    })

def deletefeedback(request):
    fid = request.GET.get('id')
    tbl_feedback.objects.filter(id=fid).delete()
    return HttpResponseRedirect('/viewfeedback/')

#user
def useraboutus(request):
       return render(request,'Home/useraboutus.html')

def usercontactus(request):
       return render(request,'Home/usercontactus.html')

def userpage(request):
       user_id = request.session.get('id')
       userdata = tbl_user.objects.filter(id=user_id)
       username = request.session.get('username')
       return render(request,'Home/userpage.html',{'userdata': userdata,'username': username})

def profile(request):
    user_id=request.session['id']
    userdata=tbl_user.objects.all().filter(id=user_id)
    return render(request,'Home/profile.html',{'userdata':userdata})

def editprofile(request):
    user_id = request.session.get('id')
    userdata = tbl_user.objects.get(id=user_id)

    if request.method == 'POST':
        userdata.name = request.POST['name']
        userdata.email = request.POST['email']
        userdata.phone = request.POST['phone']
        userdata.password = request.POST['password']

        userdata.save()
        return HttpResponseRedirect('/profile/')
    return render(request, 'Home/editprofile.html', {'userdata': userdata})

def userpackagedetails(request):
    package_id = request.GET.get('id')

    package = tbl_package.objects.filter(id=package_id).first()

    # FILTER RELATED DATA
    places = tbl_nearby_places.objects.filter(package_id=package_id)
    hotels = tbl_hotel.objects.filter(package_id=package_id)

    return render(request, 'Home/userpackagedetails.html', {
        'package': package,
        'places': places,
        'hotels': hotels
    })
     
    



def userviewdestination(request):
    category = request.GET.get('category')
    data = tbl_destination.objects.filter(category=category)
    username = request.session.get('username')
    return render(request, 'Home/userpage.html', {'data': data,'username':username})


def destinationdetails(request):

    id = request.GET['id']

    destination = tbl_destination.objects.get(id=id)
    images = tbl_destination_images.objects.filter(destination=id)

    return render(request, "Home/destinationdetails.html", {'destination': destination,'images': images})


def uploadgallery(request):
    id = request.GET['id']
    destination = tbl_destination.objects.get(id=id)
    images = tbl_destination_images.objects.filter(destination=id)

    if request.method == "POST":

        files = request.FILES.getlist('images')

        for f in files:
            tbl_destination_images.objects.create(
                destination=destination,
                image=f
            )

    return render(request,"Admin/uploadgallery.html",{'destination': destination,'images': images})


from decimal import Decimal

def addtofavourite(request):
    if request.method != "POST":
        return redirect("/userpage/")

    package_id = request.POST.get("package_id")
    members = int(request.POST.get("members") or 1)
    days = int(request.POST.get("days") or 1)

    user_id = request.session.get('id')
    if not user_id:
        return redirect("/login/")

    try:
        user = tbl_user.objects.get(id=user_id)
        package = tbl_package.objects.get(id=package_id)
    except tbl_user.DoesNotExist or tbl_package.DoesNotExist:
        return redirect("/userpage/")

    total = Decimal(package.price) * members * days

    # Check if already in favourites
    fav = tbl_favourite.objects.filter(user=user, package=package).first()
    if fav:
        fav.members = members
        fav.days = days
        fav.total_amount = total
        fav.save()
    else:
        tbl_favourite.objects.create(
            user=user,
            package=package,
            members=members,
            days=days,
            total_amount=total
        )

    return redirect("/favouritecart/")

from datetime import datetime

def updatetraveldate(request):
    if request.method == "POST":
        fav_id = request.POST.get('fav_id')
        travel_date_str = request.POST.get('travel_date')

        if not fav_id or not travel_date_str:
            return HttpResponseRedirect('/viewfavourites/')

        fav = tbl_favourite.objects.get(id=fav_id)
        travel_date = datetime.strptime(travel_date_str, "%Y-%m-%d").date()

        # Prevent past date
        if travel_date < date.today():
            travel_date = date.today()

        fav.travel_date = travel_date
        fav.save()

        return HttpResponseRedirect('/viewfavourites/')

def deletefavourite(request):
    if request.method == "POST":
        fav_id = request.POST.get("fav_id")
        if fav_id:
            tbl_favourite.objects.filter(id=fav_id).delete()
    return HttpResponseRedirect('/viewfavourites/')

from datetime import datetime, date

def editfavourite(request):
    fav_id = request.GET.get('fav_id') or request.POST.get('fav_id')
    fav = tbl_favourite.objects.get(id=fav_id)

    if request.method == "POST":
        members = int(request.POST.get('members', fav.members))
        days = int(request.POST.get('days', fav.days))
        travel_date_str = request.POST.get('travel_date')

        # Correct conversion
        if travel_date_str:
            travel_date = datetime.strptime(travel_date_str, "%Y-%m-%d").date()
        else:
            travel_date = fav.travel_date

        # Prevent past date
        today = date.today()
        if travel_date < today:
            travel_date = today

        fav.members = members
        fav.days = days
        fav.travel_date = travel_date
        fav.total_amount = members * days * fav.package.price
        fav.save()

        return HttpResponseRedirect('/viewfavourites/')

    return render(request, 'Home/editfavourite.html', {
        'fav': fav,
        'today': date.today()
    })

from datetime import datetime

from datetime import date
from django.shortcuts import render, redirect

def viewfavourites(request):
    user_id = request.session.get('id')

    if not user_id:
        return redirect("/login/")

    try:
        user = tbl_user.objects.get(id=user_id)
    except tbl_user.DoesNotExist:
        request.session.flush()
        return redirect("/login/")

    # 👇 Show ONLY unpaid packages
    favourites = tbl_favourite.objects.filter(user=user, is_paid=False)

    return render(request, 'Home/viewfavourites.html', {
        'favourites': favourites,
        'today': date.today()
    })

def favouritecart(request):
    user_id = request.session.get('id')
    if not user_id:
        return redirect("/login/")

    user = tbl_user.objects.get(id=user_id)

    # 🔥 Only unpaid favourites
    favourites = tbl_favourite.objects.filter(user=user, is_paid=False)

    return render(request, 'Home/favouritecart.html', {
        'favourites': favourites,
        'today': date.today()
    })

from datetime import datetime, date
from decimal import Decimal
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from .models import tbl_user, tbl_package, tbl_favourite

# -----------------------------
# Book favourite (set members/days/travel_date)
# -----------------------------
def bookfavourite(request):
    if request.method != "POST":
        return HttpResponseRedirect("/favouritecart/")

    fav_id = request.POST.get("fav_id")
    if not fav_id:
        return redirect("/favouritecart/")

    fav = tbl_favourite.objects.get(id=fav_id)

    # Get form data, fallback to existing values
    members = int(request.POST.get("members") or fav.members)
    days = int(request.POST.get("days") or fav.days)
    travel_date_str = request.POST.get("travel_date")

    # Convert string to date safely
    if travel_date_str:
        travel_date = datetime.strptime(travel_date_str, "%Y-%m-%d").date()
    else:
        travel_date = fav.travel_date or date.today()

    # Prevent past travel dates
    if travel_date < date.today():
        travel_date = date.today()

    # Update favourite
    fav.members = members
    fav.days = days
    fav.travel_date = travel_date
    fav.total_amount = Decimal(fav.package.price) * members * days
    fav.save()

    return redirect(f'/paymentpage/?fav_id={fav.id}')


# -----------------------------
# Update travel date for favourite
# -----------------------------
def updatetraveldate(request):
    if request.method != "POST":
        return HttpResponseRedirect("/viewfavourites/")

    fav_id = request.POST.get('fav_id')
    travel_date_str = request.POST.get('travel_date')

    if not fav_id or not travel_date_str:
        return HttpResponseRedirect("/viewfavourites/")

    fav = tbl_favourite.objects.get(id=fav_id)

    # Convert string to date
    travel_date = datetime.strptime(travel_date_str, "%Y-%m-%d").date()

    # Prevent past date
    if travel_date < date.today():
        travel_date = date.today()

    fav.travel_date = travel_date
    fav.save()

    return HttpResponseRedirect('/viewfavourites/')

def removefavourite(request):
    if request.method == "POST":
        fav_id = request.POST.get("fav_id")
        fav = tbl_favourite.objects.get(id=fav_id)
        fav.delete()
        return HttpResponseRedirect("/favouritecart/")


def paymentpage(request):
    fav_id = request.GET.get('fav_id')
    if not fav_id:
        return redirect('/viewfavourites/')

    fav = tbl_favourite.objects.filter(id=fav_id).first()
    if not fav:
        return redirect('/viewfavourites/')

    return render(request, 'Home/payment.html', {'fav': fav})



from django.db import transaction

def processpayment(request):
    if request.method != "POST":
        return redirect('/viewfavourites/')

    fav_id = request.POST.get('fav_id')
    fav = tbl_favourite.objects.filter(id=fav_id).first()
    if not fav:
        return redirect('/viewfavourites/')

    user = tbl_user.objects.get(id=request.session.get('id'))

    with transaction.atomic():

        # Save payment
        payment = Payment.objects.create(
            card_name=request.POST.get('card_name'),
            card_number=request.POST.get('card_number')[-4:],
            expiry_month=request.POST.get('expiry_month'),
            expiry_year=request.POST.get('expiry_year'),
            cvv=request.POST.get('cvv'),
            amount=fav.total_amount,
            status="Success"
        )

        # Save order
        tbl_order.objects.create(
            user=user,
            favourite=fav,  # safe now if using SET_NULL
            package_name=fav.package.package_name,
            main_place=fav.package.main_place,
            members=fav.members,
            days=fav.days,
            travel_date=fav.travel_date,
            amount=fav.total_amount,
            status="Success"
        )

        # Delete favourite
        fav.is_paid = True
        fav.save()

    return redirect(f'/paymentsuccess/?payment_id={payment.id}')

def paymentsuccess(request):
    payment_id = request.GET.get('payment_id')
    payment = Payment.objects.filter(id=payment_id).first()
    if not payment:
        return redirect('/favouritecart/')
    return render(request, "Home/paymentsuccess.html", {"payment": payment})

def orderhistory(request):
    user_id = request.session.get('id')
    if not user_id:
        return redirect('/login/')

    user = tbl_user.objects.get(id=user_id)
    orders = tbl_order.objects.filter(user=user).order_by('payment_date')

    return render(request, "Home/orderhistory.html", {"orders": orders})



from django.shortcuts import render, redirect
from .models import tbl_user, tbl_feedback

def feedback(request):

    message = ""
    message_type = ""

    # Get logged in user id
    user_id = request.session.get('id')

    if not user_id:
        return redirect('/login/')

    # Get user object
    try:
        user = tbl_user.objects.get(id=user_id)
    except tbl_user.DoesNotExist:
        return redirect('/login/')

    if request.method == "POST":

        rating = request.POST.get("rating")
        feedback_text = request.POST.get("feedback")

        if not rating or not feedback_text:
            message = "All fields are required!"
            message_type = "danger"

        else:
            tbl_feedback.objects.create(
                user=user,                 # Name from DB
                email=user.email,          # Email from DB (SECURE)
                rating=rating,
                feedback=feedback_text
            )

            message = "Thank you! Your feedback submitted successfully."
            message_type = "success"

    return render(request, "Home/feedback.html", {
        "user": user,
        "message": message,
        "message_type": message_type
    })

def invoice(request):
    order_id = request.GET.get('order_id')
    user_id = request.session.get('id')

    order = tbl_order.objects.filter(id=order_id, user_id=user_id).first()

    if not order:
        return redirect('/orderhistory/')

    return render(request, "Home/invoice.html", {"order": order})

def deleteuser(request):
    if request.method == "POST":
        user_id = request.POST.get('id')
        tbl_user.objects.get(id=user_id).delete()
    return redirect('/userdetails/')