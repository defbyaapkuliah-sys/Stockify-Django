from getpass import getpass
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User, Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
class Command(BaseCommand):
    def add_arguments(self,p):
        p.add_argument('username'); p.add_argument('role',choices=['Admin','Petugas Gudang','Manajer'])
    def handle(self,*args,**o):
        if User.objects.filter(username=o['username']).exists(): raise CommandError('Username sudah digunakan.')
        u=User(username=o['username'])
        while True:
            password=getpass('Password: ')
            if password!=getpass('Ulangi password: '): self.stdout.write('Password berbeda.'); continue
            try: validate_password(password,u)
            except ValidationError as e: self.stdout.write('; '.join(e.messages)); continue
            break
        u.set_password(password); u.save(); u.groups.add(Group.objects.get_or_create(name=o['role'])[0]); self.stdout.write(self.style.SUCCESS('Akun berhasil dibuat.'))
