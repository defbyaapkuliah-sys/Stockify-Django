from django.test import TestCase
from django.contrib.auth.models import User,Group
from django.urls import reverse
from .models import Product,Category,Supplier,Movement
class InventoryTests(TestCase):
    def setUp(self):
        self.p=Product.objects.create(code='T1',name='Test',category=Category.objects.create(name='Test'),supplier=Supplier.objects.create(name='Test'),stock=10)
        self.staff=User.objects.create_user('staff',password='testpass123')
        self.manager=User.objects.create_user('manager',password='testpass123')
        self.staff.groups.add(Group.objects.create(name='Petugas Gudang'))
        self.manager.groups.add(Group.objects.create(name='Manajer'))
    def test_flow(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code,200)
        self.client.post(reverse('movement',args=['IN']),{'product':self.p.pk,'quantity':5})
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,15)
        self.client.post(reverse('movement',args=['OUT']),{'product':self.p.pk,'quantity':4})
        m=Movement.objects.get(kind='OUT'); self.p.refresh_from_db(); self.assertEqual(self.p.stock,15)
        self.assertEqual(self.client.post(reverse('decide',args=[m.pk,'approve'])).status_code,403)
        self.client.force_login(self.manager)
        self.client.post(reverse('decide',args=[m.pk,'approve']))
        self.client.post(reverse('decide',args=[m.pk,'approve']))
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,11)
        self.assertEqual(self.client.get(reverse('movement',args=['IN'])).status_code,403)
    def test_insufficient(self):
        self.client.force_login(self.staff)
        self.client.post(reverse('movement',args=['OUT']),{'product':self.p.pk,'quantity':100})
        self.assertFalse(Movement.objects.exists())
