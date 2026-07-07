import datetime

from django.db import models

# Customer model to store customer information
class Customer(models.Model):
    name=models.CharField(max_length=50)  # Customer name
    gender=models.CharField(max_length=6)  # Customer gender
    address=models.TextField()  # Customer address
    pincode=models.IntegerField()  # Customer pincode
    contactno=models.CharField(max_length=15)  # Customer contact number
    emailaddress=models.EmailField(max_length=50,primary_key=True)  # Customer email address as primary key
    password = models.CharField(max_length=20, null=True)  # Customer password
    regdate=models.DateTimeField(auto_now_add=True)  # Date of registration

    # Method to check if a customer exists
    def is_exists(self):
        if Customer.objects.filter(emailaddress=self.emailaddress):
            return True
        else:
            return False  # Corrected to return False instead of not returning anything

    # Static method to get a customer by email
    @staticmethod
    def get_customer_by_email(email):
        return Customer.objects.get(emailaddress=email)

# Login model to store login credentials
class Login(models.Model):
    userid=models.CharField(max_length=50,primary_key=True)  # User ID as primary key
    password=models.CharField(max_length=20)  # Password
    usertype=models.CharField(max_length=30)  # User type

# Category model to store product categories
class Category(models.Model):
    name= models.CharField(max_length=50)  # Category name

    def __str__(self):
        return self.name  # Return category name as string representation

    # Static method to get all categories
    @staticmethod
    def get_all_category():
        return Category.objects.all()

# Owner model to store owner information
class Owner(models.Model):
    name = models.CharField(max_length=255)  # Owner name
    email = models.EmailField(max_length=255, unique=True)  # Owner email as unique
    password = models.CharField(max_length=255)  # Owner password

    def __str__(self):
        return self.name  # Return owner name as string representation

# Product model to store product information
class Product(models.Model):
    name= models.CharField(max_length=50)  # Product name
    price= models.IntegerField(default=0)  # Product price
    desc =models.CharField(max_length=200)  # Product description
    category= models.ForeignKey(Category, on_delete=models.CASCADE, default=1)  # Category foreign key
    image= models.ImageField(upload_to='newproducts/')  # Product image
    stock = models.IntegerField(default=0)  # Product stock  # New field for stock

    # Method to check if product is in stock
    def is_in_stock(self):
        return self.stock > 0

    # Static method to get products by category ID
    @staticmethod
    def get_products_by_categoryid(category_id):
        return Product.objects.filter(category=category_id)

    # Static method to get all products
    @staticmethod
    def get_all_products():
        return Product.objects.all()

    # Static method to get a product by ID
    @staticmethod
    def get_product_by_id(productid):
        return Product.objects.get(id=productid)

# Orders model to store order information
class Orders(models.Model):
    customer=models.ForeignKey(Customer,on_delete=models.DO_NOTHING)  # Customer foreign key
    product=models.ForeignKey(Product,on_delete=models.DO_NOTHING)  # Product foreign key
    price=models.IntegerField()  # Order price
    address=models.CharField(max_length=200)  # Order address
    pincode=models.CharField(max_length=10)  # Order pincode
    quantity= models.IntegerField()  # Order quantity
    order_date=models.DateField(default=datetime.datetime.today)  # Order date
    completed= models.BooleanField(default=False)  # Order completion status
    customeremail=models.CharField(max_length=200)  # Customer email

# ShoppingCart model to store shopping cart information
class ShoppingCart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.DO_NOTHING)  # Customer foreign key
    product = models.ForeignKey(Product, on_delete=models.DO_NOTHING)  # Product foreign key
    quantity = models.IntegerField()  # Quantity in cart
    customeremail=models.CharField(max_length=200)  # Customer email


