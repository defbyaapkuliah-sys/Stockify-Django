from django import forms
from .models import Product, Category, Supplier
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['code','name','category','supplier','minimum_stock','price','image']
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'
class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = '__all__'
class MovementForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.all(), label='Barang')
    quantity = forms.IntegerField(min_value=1, label='Jumlah unit')
    note = forms.CharField(max_length=250, required=False, label='Keterangan')
class OpnameForm(MovementForm):
    quantity = forms.IntegerField(min_value=0, label='Stok fisik aktual')
