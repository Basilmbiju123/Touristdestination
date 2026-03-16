from django.db import models

# Create your models here.
class tbl_user(models.Model):
    name=models.CharField(max_length=40,default='')
    email=models.CharField(max_length=40,default='',unique=True)
    phone=models.CharField(max_length=40,default='')
    password=models.CharField(max_length=40,default='')
    user_role=models.CharField(max_length=40,default='')
    status=models.CharField(max_length=40,default='')



class tbl_destination(models.Model):
    name=models.CharField(max_length=40,default='',unique=True)
    district=models.CharField(max_length=40,default='')
    category=models.CharField(max_length=40,default='')
    image=models.FileField(upload_to='destinationimage/',default='')
    description=models.CharField(max_length=40,default='')
    price=models.CharField(max_length=40,default='')
    location = models.CharField(max_length=200, default='Not Specified')
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    


class tbl_destination_images(models.Model):
    destination = models.ForeignKey(tbl_destination, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='destinationgallery/')

class tbl_package(models.Model):
    package_name = models.CharField(max_length=150)   
    main_place = models.CharField(max_length=150,unique=True)     
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    days = models.IntegerField()
    image = models.ImageField(upload_to='package/')


class tbl_nearby_places(models.Model):
    package = models.ForeignKey(tbl_package, on_delete=models.CASCADE)
    place_name = models.CharField(max_length=150,unique=True)
    place_description = models.TextField()
    place_image = models.ImageField(upload_to='nearby_places/')


# MULTIPLE PLACE IMAGES
class tbl_place_image(models.Model):
    nearby = models.ForeignKey(tbl_nearby_places,
                               on_delete=models.CASCADE,
                               related_name='images')
    image = models.ImageField(upload_to='nearby_places/')


# HOTEL DETAILS
class tbl_hotel(models.Model):
    package = models.ForeignKey(tbl_package, on_delete=models.CASCADE)
    hotelname = models.CharField(max_length=100)
    phone=models.CharField(max_length=40,default='')
    roomdescription = models.TextField()



# MULTIPLE HOTEL IMAGES
class tbl_hotel_image(models.Model):
    hotel = models.ForeignKey(tbl_hotel,
                              on_delete=models.CASCADE,
                              related_name='images')
    image = models.ImageField(upload_to='hotel_rooms/')


class tbl_favourite(models.Model):
    user = models.ForeignKey(tbl_user, on_delete=models.CASCADE)
    package = models.ForeignKey(tbl_package, on_delete=models.CASCADE)
    members = models.IntegerField(null=True)
    days = models.IntegerField(null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    travel_date = models.DateField(null=True, blank=True)
    is_paid = models.BooleanField(default=False)

from django.db import models
from django.utils import timezone

class Payment(models.Model):
    card_name = models.CharField(max_length=100)
    card_number = models.CharField(max_length=16)
    expiry_month = models.CharField(max_length=2)
    expiry_year = models.CharField(max_length=4)
    cvv = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(default=timezone.now)  # stores payment timestamp
    status = models.CharField(max_length=20, default="Pending")  # Pending / Success / Failed

    def __str__(self):
        return f"{self.card_name} - ₹{self.amount} ({self.status})"
    
from django.db import models

class tbl_order(models.Model):
    user = models.ForeignKey('tbl_user', on_delete=models.CASCADE)  # link to user
    favourite = models.ForeignKey(tbl_favourite,on_delete=models.SET_NULL, null=True,blank=True)
    package_name = models.CharField(max_length=200)
    main_place = models.CharField(max_length=200)
    members = models.IntegerField()
    days = models.IntegerField()
    travel_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, default="Success")
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.package_name} - {self.amount}"
    

class tbl_feedback(models.Model):
    user = models.ForeignKey('tbl_user', on_delete=models.CASCADE)
    email = models.EmailField()   # User types this
    rating = models.IntegerField()
    feedback = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.name

