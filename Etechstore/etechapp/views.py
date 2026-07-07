from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count, F, Q, Sum, Case, When, DecimalField
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    CategoryForm,
    DamageEntryForm,
    ProductForm,
    RegisterForm,
    SaleForm,
    StockEntryForm,
    SupplierForm,
)
from .models import Category, DamageEntry, Product, Sale, StockEntry, Supplier


def _admin_only(user):
    return user.is_superuser


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! You are now logged in.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'etechapp/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    stock_total = products.aggregate(
        total=Sum(F('quantity') * F('cost_price'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0

    profit_total = products.aggregate(
        total=Sum(
            Case(
                When(sale_price__gt=F('cost_price'),
                     then=(F('sale_price') - F('cost_price')) * F('quantity')),
                default=0,
                output_field=DecimalField(max_digits=20, decimal_places=2),
            )
        )
    )['total'] or 0

    loss_total = products.aggregate(
        total=Sum(
            Case(
                When(sale_price__lt=F('cost_price'),
                     then=(F('cost_price') - F('sale_price')) * F('quantity')),
                default=0,
                output_field=DecimalField(max_digits=20, decimal_places=2),
            )
        )
    )['total'] or 0

    total_units_left = products.aggregate(total=Sum('quantity'))['total'] or 0
    sales_revenue_total = Sale.objects.aggregate(
        total=Sum(F('sale_price') * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    sold_profit_total = Sale.objects.aggregate(
        total=Sum((F('sale_price') - F('product__cost_price')) * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0

    low_stock = products.filter(quantity__lte=F('reorder_level'))

    # Daily sales and monthly profit/loss (UGX display happens in templates)
    now = timezone.now()
    today = now.date()

    daily_sales_total = Sale.objects.filter(created_at__date=today).aggregate(
        total=Sum(F('sale_price') * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0

    monthly_agg = Sale.objects.filter(created_at__year=now.year, created_at__month=now.month).aggregate(
        total_profit=Sum((F('sale_price') - F('product__cost_price')) * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )
    monthly_total = monthly_agg['total_profit'] or 0
    monthly_profit_total = monthly_total if monthly_total > 0 else 0
    monthly_loss_total = abs(monthly_total) if monthly_total < 0 else 0
    recent_sales = Sale.objects.select_related('product').order_by('-created_at')[:8]
    recent_stock = StockEntry.objects.select_related('product').order_by('-created_at')[:8]

    context = {
        'products': products,
        'categories': categories,
        'stock_total': stock_total,
        'profit_total': profit_total,
        'loss_total': loss_total,
        'total_units_left': total_units_left,
        'sales_revenue_total': sales_revenue_total,
        'sold_profit_total': sold_profit_total,
        'low_stock': low_stock,
        'recent_sales': recent_sales,
        'recent_stock': recent_stock,
    }
    return render(request, 'etechapp/dashboard.html', context)


@login_required
@login_required
def product_list(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.select_related('category').order_by('name')
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    return render(request, 'etechapp/product_list.html', {'products': products, 'query': query})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Product added successfully.')
        return redirect('product_list')
    return render(request, 'etechapp/product_form.html', {'form': form, 'title': 'Add Product'})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, 'Product updated successfully.')
        return redirect('product_list')
    return render(request, 'etechapp/product_form.html', {'form': form, 'title': 'Edit Product'})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, 'Product removed from stock.')
    return redirect('product_list')


@login_required
def category_list(request):
    categories = Category.objects.order_by('name')
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category created successfully. You can now add products.')
        return redirect('product_list')
    return render(request, 'etechapp/category_list.html', {'categories': categories, 'form': form})


@login_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)
    if form.is_valid():
        form.save()
        messages.success(request, 'Category updated successfully.')
        return redirect('category_list')
    return render(request, 'etechapp/product_form.html', {'form': form, 'title': 'Edit Category'})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('category_list')


@login_required
@login_required
def stock_add(request):
    form = StockEntryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Stock updated successfully.')
        return redirect('stock_add')
    recent_stock = StockEntry.objects.select_related('product').order_by('-created_at')[:10]
    return render(request, 'etechapp/stock_add.html', {'form': form, 'recent_stock': recent_stock})


@login_required
def sale_list(request):
    sales = Sale.objects.select_related('product').order_by('-created_at')
    form = SaleForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Sale recorded and stock adjusted.')
        return redirect('sale_list')
    return render(request, 'etechapp/sale_list.html', {'sales': sales, 'form': form})


@login_required
def supplier_list(request):
    suppliers = Supplier.objects.order_by('name')
    return render(request, 'etechapp/supplier_list.html', {'suppliers': suppliers})


@login_required
def supplier_detail(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    return render(request, 'etechapp/supplier_detail.html', {'supplier': supplier})


@login_required
def supplier_create(request):
    form = SupplierForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Supplier added successfully.')
        return redirect('supplier_list')
    return render(request, 'etechapp/supplier_form.html', {'form': form, 'title': 'Add Supplier'})


@login_required
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    form = SupplierForm(request.POST or None, instance=supplier)
    if form.is_valid():
        form.save()
        messages.success(request, 'Supplier updated successfully.')
        return redirect('supplier_list')
    return render(request, 'etechapp/supplier_form.html', {'form': form, 'title': 'Edit Supplier'})


@login_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    supplier.delete()
    messages.success(request, 'Supplier deleted successfully.')
    return redirect('supplier_list')


@login_required
def stock_remove(request):
    form = DamageEntryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Damaged stock removed successfully.')
        return redirect('stock_remove')
    recent_damage = DamageEntry.objects.select_related('product').order_by('-created_at')[:10]
    return render(request, 'etechapp/stock_remove.html', {'form': form, 'recent_damage': recent_damage})


@login_required
def sale_cancel(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if not request.user.is_superuser:
        messages.error(request, 'Only administrators can cancel sales.')
        return redirect('sale_list')
    sale.product.quantity += sale.quantity
    sale.product.save(update_fields=['quantity'])
    sale.delete()
    messages.success(request, 'Sale canceled and stock restored.')
    return redirect('sale_list')


@login_required
def sale_receipt(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, 'etechapp/sale_receipt.html', {'sale': sale})


@login_required
def reports(request):
    now = timezone.now()
    today = now.date()
    daily_income = Sale.objects.filter(created_at__date=today).aggregate(
        total=Sum(F('sale_price') * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    weekly_income = Sale.objects.filter(
        created_at__gte=now - timezone.timedelta(days=7)
    ).aggregate(
        total=Sum(F('sale_price') * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    monthly_income = Sale.objects.filter(created_at__year=now.year, created_at__month=now.month).aggregate(
        total=Sum(F('sale_price') * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    profit = Sale.objects.aggregate(
        total=Sum((F('sale_price') - F('product__cost_price')) * F('quantity'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    loss = Sale.objects.aggregate(
        total=Sum(
            Case(
                When(sale_price__lt=F('product__cost_price'), then=(F('product__cost_price') - F('sale_price')) * F('quantity')),
                default=0,
                output_field=DecimalField(max_digits=20, decimal_places=2),
            )
        )
    )['total'] or 0
    stock_value = Product.objects.aggregate(
        total=Sum(F('quantity') * F('cost_price'), output_field=DecimalField(max_digits=20, decimal_places=2))
    )['total'] or 0
    best_sellers = Sale.objects.values('product__name').annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:10]
    low_stock = Product.objects.filter(quantity__lte=F('reorder_level')).order_by('quantity')
    context = {
        'daily_income': daily_income,
        'weekly_income': weekly_income,
        'monthly_income': monthly_income,
        'profit': profit,
        'loss': loss,
        'stock_value': stock_value,
        'best_sellers': best_sellers,
        'low_stock': low_stock,
    }
    return render(request, 'etechapp/reports.html', context)
