from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class RegistrationModel(models.Model):
    # auth_user
    registration = models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    user_gender = models.CharField(max_length=200)
    user_phone = models.CharField(max_length=10)
    user_address = models.CharField(max_length=200)
    is_approved = models.BooleanField(null=True, blank=True) 
    temp_password = models.CharField(max_length=100, null=True, blank=True) 
    is_processed = models.BooleanField(default=False)
    image = models.ImageField(upload_to='book_images/', null=True, blank=True)



# for book model
class BookModel(models.Model):
    title = models.CharField(max_length=255)  
    author = models.CharField(max_length=255)  # 
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # Rental price of the book
    stock = models.PositiveIntegerField(default=0)  
    image = models.ImageField(upload_to='book_images/', blank=True, null=True) 
    publisher_id = models.CharField(max_length=100, null=True) 


# for purchase

class PurchaseModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)  
    book = models.ForeignKey(BookModel, on_delete=models.CASCADE, null=True)
    customer_name = models.CharField(max_length=200)
    customer_location = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    payment_method = models.CharField(max_length=50, null=True)  # New field added
    purchase_date = models.DateTimeField(auto_now_add=True, null=True)
   



    def __str__(self):
        return f"{self.book.title} rented by {self.user.username}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_profile')
    user_phone = models.CharField(max_length=15, blank=True, null=True)
    user_address = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"



