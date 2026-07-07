from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def product_count(self):
        return self.products.count()


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products'
    )
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=0)
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    sale_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def stock_value(self):
        return self.quantity * self.cost_price

    @property
    def profit_margin(self):
        return self.sale_price - self.cost_price

    @property
    def potential_profit(self):
        return self.profit_margin * self.quantity if self.profit_margin > 0 else 0

    @property
    def potential_loss(self):
        return abs(self.profit_margin * self.quantity) if self.profit_margin < 0 else 0

    @property
    def status(self):
        return 'LOW' if self.quantity <= self.reorder_level else 'OK'


class Supplier(models.Model):
    name = models.CharField(max_length=180)
    contact_person = models.CharField(max_length=180, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class DamageEntry(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='damage_entries')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    note = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.pk:
            self.product.quantity = max(self.product.quantity - self.quantity, 0)
            self.product.save(update_fields=['quantity'])
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Removed {self.quantity} damaged units from {self.product.name}"


class StockEntry(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_entries')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    note = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.pk:
            self.product.quantity += self.quantity
            self.product.save(update_fields=['quantity'])
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Added {self.quantity} to {self.product.name}"


class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    sale_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.pk:
            self.product.quantity = max(self.product.quantity - self.quantity, 0)
            self.product.save(update_fields=['quantity'])
        super().save(*args, **kwargs)

    @property
    def revenue(self):
        return self.quantity * self.sale_price

    @property
    def profit(self):
        return self.quantity * (self.sale_price - self.product.cost_price)

    def __str__(self):
        return f"Sale {self.quantity}x {self.product.name}"
