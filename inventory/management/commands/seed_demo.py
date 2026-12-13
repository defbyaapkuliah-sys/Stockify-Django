from django.core.management.base import BaseCommand
from django.db import transaction
from inventory.models import Category,Supplier,Product
class Command(BaseCommand):
    help = 'Menambah contoh barang tanpa menimpa data yang sudah ada.'
    @transaction.atomic
    def handle(self,*args,**kwargs):
        suppliers = [Supplier.objects.get_or_create(name=n)[0] for n in ['PT Elektronik Demo','CV Aksesori Demo','CV ATK Demo']]
        cats = {n:Category.objects.get_or_create(name=n)[0] for n in ['Elektronik','Aksesori','ATK']}
        rows = [('Laptop ASUS','Elektronik',15,7500000,0),('Mouse Logitech','Aksesori',30,150000,1),('Keyboard','Aksesori',20,250000,1),('Printer Epson','Elektronik',3,2500000,0),('Kertas A4','ATK',50,55000,2),('Flashdisk 32 GB','Aksesori',25,75000,1)]
        for i,(name,cat,stock,price,s) in enumerate(rows,1):
            Product.objects.get_or_create(code=f'BRG{i:03}',defaults={'name':name,'category':cats[cat],'supplier':suppliers[s],'stock':stock,'price':price})
        self.stdout.write(self.style.SUCCESS('Data contoh siap.'))
