import random

from django.core.management.base import BaseCommand
from faker import Faker

from apps.users.models import User


class Command(BaseCommand):
    help = 'Создаёт N рандомных пользователей'

    def add_arguments(self, parser):
        parser.add_argument(
            'count', type=int, nargs='?', default=5,
            help='Сколько пользователей создать (по умолчанию 5)'
        )

    def handle(self, *args, **options):
        count = options['count']
        fake = Faker("ru_RU")

        created = 0
        for i in range(count):
            try:
                User.objects.create(
                    email=fake.unique.email(),
                    username=fake.first_name(),
                    phone=f"+7{random.randint(9000000000, 9999999999)}",
                    age=random.randint(14, 100),
                )
                created += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Произошла ошибка: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Создано пользователей: {created}'))
