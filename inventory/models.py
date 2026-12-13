from django.db import models
from django.core.validators import MinValueValidator
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    def __str__(self): return self.name
class Supplier(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    def __str__(self): return self.name
class Product(models.Model):
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=150)
    category = models.ForeignKey(Category,on_delete=models.PROTECT)
    supplier = models.ForeignKey(Supplier,on_delete=models.PROTECT)
    stock = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=5)
    price = models.DecimalField(max_digits=12,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    image = models.ImageField(upload_to='products/',blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name
    @property
    def status(self):
        if self.stock == 0: return 'Habis'
        if self.stock <= self.minimum_stock: return 'Menipis'
        return 'Tersedia'


class Movement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    kind = models.CharField(max_length=3, choices=[('IN','Masuk'),('OUT','Keluar'),('ADJ','Opname')])
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=10, choices=[('PENDING','Menunggu'),('APPROVED','Disetujui'),('REJECTED','Ditolak')], default='PENDING')
    note = models.CharField(max_length=250, blank=True)
    created_by = models.ForeignKey('auth.User', on_delete=models.PROTECT, related_name='stock_requests')
    approved_by = models.ForeignKey('auth.User', on_delete=models.PROTECT, related_name='stock_decisions', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    delta = models.IntegerField(default=0)
    class Meta:
        ordering = ['-created_at']
