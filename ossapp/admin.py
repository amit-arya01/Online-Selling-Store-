from django.contrib import admin
from . models import Login, Customer, Product, Category, ShoppingCart, Orders, Owner

# Custom admin class for Product model
class AdminProduct(admin.ModelAdmin):
    list_display=['name','price','desc','image', 'stock'] # Include stock in the display

# Custom admin class for Category model
class AdminCategory(admin.ModelAdmin):
    list_display=['name']

# Custom admin class for Customer model
class AdminCustomer(admin.ModelAdmin):
    list_display = ['name', 'emailaddress', 'pincode', 'regdate']
    # Disable add and change permissions for Customer model
    def has_add_permission(self, _request, _=None):
        return False
    def has_change_permission(self, _request, _=None):
        return False

# Custom admin class for Orders model
class AdminOrders(admin.ModelAdmin):
    list_display=['customer','product','price','quantity','order_date']

# Custom admin class for ShoppingCart model
class AdminShoppingCart(admin.ModelAdmin):
    list_display=['customer', 'product', 'quantity']

# Register models with their custom admin classes
admin.site.register(Login)
admin.site.register(Customer,AdminCustomer)
admin.site.register(Product,AdminProduct)
admin.site.register(Category,AdminCategory)
admin.site.register(ShoppingCart, AdminShoppingCart)
admin.site.register(Orders, AdminOrders)
admin.site.register(Owner)
