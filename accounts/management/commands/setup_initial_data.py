from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group


class Command(BaseCommand):
    help = 'Set up initial data: groups and superuser'

    def handle(self, *args, **options):
        groups = ['SuperAdmin', 'Admin', 'User']
        for group_name in groups:
            group, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created group: {group_name}'))
            else:
                self.stdout.write(f'Group already exists: {group_name}')

        if not User.objects.filter(username='SuperAdmin').exists():
            user = User.objects.create_user(
                username='SuperAdmin',
                email='superadmin@gmail.com',
                password='superadmin123'
            )
            user.groups.add(Group.objects.get(name='SuperAdmin'))
            self.stdout.write(self.style.SUCCESS('Created superuser: SuperAdmin'))
        else:
            self.stdout.write('SuperAdmin user already exists')

        self.stdout.write(self.style.SUCCESS('Initial data setup complete!'))