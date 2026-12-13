from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Group, User
from django.core.management import call_command
class Command(BaseCommand):
    help='Membuat grup dan akun demo dengan password yang dimasukkan sendiri.'
    def add_arguments(self,parser):
        parser.add_argument('--demo',action='store_true')
    def handle(self,*args,**opts):
        for role in ('Admin','Petugas Gudang','Manajer'):
            Group.objects.get_or_create(name=role)
        if opts['demo']:
            for username,role in [('petugas','Petugas Gudang'),('manajer','Manajer')]:
                if not User.objects.filter(username=username).exists():
                    self.stdout.write('Buat password untuk '+username)
                    call_command('create_role_user',username,role)
                else:
                    u=User.objects.get(username=username)
                    if not u.groups.filter(name=role).exists():
                        self.stdout.write(self.style.WARNING(f'{username} sudah ada; atur grup manual.'))
        self.stdout.write(self.style.SUCCESS('Grup siap.'))
