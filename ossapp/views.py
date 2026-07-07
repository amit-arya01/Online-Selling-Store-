from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from . models import Product, Category, Customer,Orders,ShoppingCart,Owner
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal
from django.db.models import Sum
from .forms import ProductForm


# View for the index page
def index(request):
    obj = Product.objects.all()
    return render(request,'index.html', {'devices':obj})


# View for the owner dashboard
def ownerdashboard(request):
    products = Product.objects.all()
    sales_data = []
    categories = {}
    for product in products:
        total_sales = Orders.objects.filter(product=product).aggregate(Sum('quantity'))['quantity__sum'] or 0
        left_stock = product.stock
        sales_data.append({
            'name': product.name,
            'total_sales': total_sales,
            'left_stock': left_stock
        })
        # Group by category
        category = product.category.name
        if category not in categories:
            categories[category] = 0
        categories[category] += total_sales
    customers = Customer.objects.all()
    return render(request, 'ownerdashboard.html', {'sales_data': sales_data, 'customers': customers, 'categories': categories})


# View for the about page
def about(request):
    return render(request,'about.html')

# View for viewing orders
def vieworders(request):
    orders = Orders.objects.all()
    return render(request,'vieworders.html',{'orders':orders})


# View for the product page
def productPage(request):
    if request.method == "POST":
        return redirect('product')
    else:
        category_id=request.GET.get('category')     
        data = {}
        if category_id:
           products= Product.get_products_by_categoryid(category_id)
        else:
          products = Product.get_all_products()
        category = Category.get_all_category()
        data['products'] = products
        data['category'] = category
        return render(request, 'product.html', data)


# View for the registration page
def register(request):
    if request.method == 'POST':
        err=None
        name= request.POST.get('name')
        email = request.POST.get('email')
        passwd = request.POST.get('password')
        addr = request.POST.get('address')
        pin = request.POST.get('pincode')
        phone = request.POST.get('phone')
        gen = request.POST.get('gender')

        #Validation
        values={'name':name,
                'email':email,
                'addr':addr,
                'pin':pin,
                'phone':phone,
                'gen':gen,}
        customer = Customer(name=name, gender=gen, address=addr, pincode=pin, contactno=phone, emailaddress=email,
                            password=passwd)

        if not name.isalpha():
            err="Invalid Name, please try again"
        if not phone.isnumeric() or len(phone)<10:
            err="Invalid Contact Number, please try again"
        if not pin.isnumeric():
            err="Invalid Pincode, please try again"
        if customer.is_exists():
            err="Email Already Exists"
        data={}
        data['err']=err
        data['values']=values
        if err:
            return render(request, 'register.html',data)
        #customer.password=make_password(passwd)
        customer.save()
        myuser = User.objects.create_user(username=email,email=email, password=passwd)
        myuser.save()

        err = "You are registered! Try Logging in"
        return render(request, 'login.html',{'err':err})
    else:
        return render(request, 'register.html')
    

# View for the owner sign in
def ownersignin(request):
    if request.method == 'POST':
        email1 = request.POST.get('email')
        password1 = request.POST.get('password')
        try:
            user=Owner.objects.get(email=email1,password=password1)
            request.session['email']=user.email
            return redirect('ownerdashboard')
        except Owner.DoesNotExist:
            return render(request,'ownerlogin.html')
        
    return render(request,'ownerlogin.html')


# View for the search results
def search_results(request):
    query = request.GET.get('query', '')
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.none()

    return render(request, 'search_results.html', {'products': products})









# View for the user sign in
def signin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if not email or not password:
            msg = "Please enter both email and password"
            return render(request, 'login.html', {'msg': msg})
            
        myuser = authenticate(username=email, password=password)
        if myuser is not None:
            login(request, myuser)
            try:
                customer = Customer.objects.get(emailaddress=request.user.username)
                cart = ShoppingCart.objects.filter(customer=customer)
                request.session['cart'] = len(cart)
                request.session['user_id'] = myuser.id
                request.session['email'] = email
                request.session.modified = True
                return redirect('product')  # Redirect to product page after login
            except Customer.DoesNotExist:
                request.session['cart'] = 0
                request.session['user_id'] = myuser.id
                request.session['email'] = email
                request.session.modified = True
                return redirect('product')  # Redirect to product page after login
        else:
            msg = "Incorrect email or password"
            return render(request, 'login.html', {'msg': msg})
    return render(request, 'login.html')




# View for the user dashboard

@login_required(redirect_field_name='login')
def user(request):
    customer = Customer.get_customer_by_email(request.user.username)
    data={}
    if request.method=='POST':
        msg=None
        err=None
        current_password=request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if customer.password==current_password:
            if new_password==confirm_password:
                customer.password=new_password
                customer.save()
                myuser=User.objects.get(username=request.user.username)
                myuser.password=make_password(new_password)
                myuser.save()
                data['msg']='Password Changed Successfully'

            else:
                return render(request, 'changepass.html', {'err': 'New password and confirm password does not match'})
        else:
            return render(request,'changepass.html',{'err':'Incorrect Password'})
    data['customer']=customer
    return render(request,'user.html',data)

# View for the user orders
@login_required(redirect_field_name='login')
def orders(request):
    orders=Orders.objects.filter(customer=request.user.username).order_by('-order_date')
    return render(request,'orders.html',{'orders':orders})

# View for changing password
@login_required(redirect_field_name='login')
def changepass(request):
    return render(request,'changepass.html')

# View for signing out
def signout(request):
    logout(request)
    request.session.flush()
    return redirect('index')


# View for buying now
@login_required(redirect_field_name='login')
def buynow(request):
    data = {}
    if request.method == 'GET':
        total = request.GET.get('total')
        if int(total) < 1:
            err = "Total cannot be zero"
            return redirect('/mycart/?err=' + err)
        method = "add_to_cart"
        customer = Customer.get_customer_by_email(request.user.username)
        cart = ShoppingCart.objects.filter(customer=customer)
        data['cart'] = cart

    else:
        method = "buy_now"
        productid = request.POST.get('product')
        product = Product.get_product_by_id(productid)
        email = request.user.username
        customer = Customer.get_customer_by_email(email)
        
        # Check stock
        if product.stock < 1:
            err = 'Insufficient stock for product'
            if product.name:
                err += ': ' + product.name
            return redirect('/mycart/?err=' + err)
        
        # Decrease stock
        product.stock -= 1
        product.save()
        
        # Save the order
        order = Orders(customer=customer, product=product, price=product.price, address=customer.address, pincode=customer.pincode, quantity=1)
        order.save()
        
        data['product'] = product
        data['customer'] = customer
        data['total'] = product.price  # Add the product price to the total

    data['method'] = method
    return render(request, 'confirm.html', data)
@login_required(redirect_field_name='login')
def checkout(request):
    if request.method == 'GET':
        try:
            customer = Customer.get_customer_by_email(request.user.username)
        except Customer.DoesNotExist:
            return redirect('/mycart/?err=Customer not found')
        
        cart = ShoppingCart.objects.filter(customer=customer)
        for items in cart:
            if items.product.stock < items.quantity:
                err = 'Insufficient stock for product'
                if items.product.name:
                    err += ': ' + items.product.name
                return redirect('/mycart/?err=' + err)
            order = Orders(customer=items.customer, product=items.product, quantity=items.quantity,
                           price=items.product.price, address=items.customer.address, pincode=items.customer.pincode)
            order.save()
            # Reduce stock level
            product = items.product
            product.stock -= items.quantity
            product.save()
        ShoppingCart.objects.filter(customer=customer).delete()
        request.session['cart'] = 0
    else:
        product = Product.get_product_by_id(request.POST.get('productid'))
        try:
            customer = Customer.get_customer_by_email(request.POST.get('email'))
        except Customer.DoesNotExist:
            return redirect('/mycart/?err=Customer not found')
        
        quantity = request.POST.get('quantity')
        if product.stock < int(quantity):
            err = 'Insufficient stock for product'
            if product.name:
                err += ': ' + product.name
            return redirect('/mycart/?err=' + err)
        order = Orders(customer=customer, product=product, price=product.price, address=customer.address, pincode=customer.pincode, quantity=quantity)
        order.save()
        # Reduce stock level
        product.stock -= int(quantity)
        product.save()

    return render(request, 'checkout.html')

# View for the user cart
@login_required(redirect_field_name='login')
def mycart(request):
    if request.method == "GET" and request.GET.get('flag') == "add_to_cart":
        category = request.GET.get('category')
        product = Product.objects.get(id=request.GET.get('product_id'))
        if product.stock < 1:
            return redirect('/product/?err=Product out of stock')
        try:
            customer = Customer.get_customer_by_email(request.user.username)
        except Customer.DoesNotExist:
            return redirect('/product/?err=Customer not found')
        
        # Check if the product is already in the cart
        cart_item = ShoppingCart.objects.filter(customer=customer, product=product).first()
        if cart_item:
            if cart_item.quantity + 1 > product.stock:
                err = 'Insufficient stock for product'
                if product.name:
                    err += ': ' + product.name
                else:
                    err += ': Unknown product'
                return redirect('/product/?err=' + err)
            cart_item.quantity += 1
            cart_item.save()
        else:
            cart = ShoppingCart(customer=customer, product=product, quantity=1)
            cart.save()
        
        # Decrease stock
        product.stock -= 1
        product.save()
        
        request.session['cart'] = request.session.get('cart') + 1
        msg = "Product Added to Cart"
        return redirect('/product/?msg=' + msg + '&category=' + category)
    
    try:
        customer = Customer.objects.get(emailaddress=request.user.username)
        cart = ShoppingCart.objects.filter(customer=customer)
    except Customer.DoesNotExist:
        cart = []
    total = sum([cartitem.product.price * cartitem.quantity for cartitem in cart])
    return render(request, 'mycart.html', {'cart': cart, 'total': total})

# View for updating the cart
@login_required(redirect_field_name='login')
def update_cart(request):
    err = None
    if request.method == 'POST':
        cart_item_id = request.POST.get('cart_item_id')
        quantity = int(request.POST.get('quantity'))
        cart_item = ShoppingCart.objects.get(id=cart_item_id)
        product = cart_item.product
        
        if quantity > 0:
            # Update stock
            product.stock += cart_item.quantity - quantity
            product.save()
            
            cart_item.quantity = quantity
            cart_item.save()
            return redirect('mycart')
        else:
            err = "Quantity cannot be less than 1"
    elif request.method == 'GET' and request.GET.get('cart_item'):
        cart_item_id = request.GET.get('cart_item')
        try:
            cart_item = ShoppingCart.objects.get(id=cart_item_id)
            product = cart_item.product
            
            # Increase stock
            product.stock += cart_item.quantity
            product.save()
            
            cart_item.delete()
            request.session['cart'] = request.session.get('cart') - 1
        except Exception as e:
            print(e)
            pass
    else:
        try:
            cart_items = ShoppingCart.objects.filter(customer=Customer.get_customer_by_email(request.user.username))
            for cart_item in cart_items:
                product = cart_item.product
                
                # Increase stock
                product.stock += cart_item.quantity
                product.save()
                
            cart_items.delete()
            request.session['cart'] = 0
            err = "Cart Empty"
        except Exception as e:
            pass
    if err:
        return redirect('/mycart/?err=' + err)
    else:
        return redirect('/mycart/')



# View for adding a product
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            new_category_name = form.cleaned_data.get('new_category')
            if new_category_name:
                category, created = Category.objects.get_or_create(name=new_category_name)
                form.instance.category = category
            form.save()
            return redirect('owner_products')
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})


# View for editing a product
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('owner_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'edit_product.html', {'form': form})


# View for deleting a product
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        return redirect('owner_products')
    return render(request, 'delete_product.html', {'product': product})

# View for the owner products
def owner_products(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'owner_products.html', {'products': products, 'categories': categories})

# View for the product detail
def product_detail(request, product_id):
    product = Product.get_product_by_id(product_id)
    return render(request, 'product_detail.html', {'product': product})

# View for the owner customers
def owner_customers(request):
    customers = Customer.objects.all()
    return render(request, 'owner_customers.html', {'customers': customers})