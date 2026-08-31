import random

from faker import Faker


def generate_users_list(count: int = 5) -> list[dict]:
    fake = Faker("ru_RU")
    users = []
    for i in range(count):
        users.append({
            "email": fake.unique.email(),
            "username": fake.first_name(),
            "phone": f"+7{random.randint(9000000000, 9999999999)}",
            "age": random.randint(14, 100),
        })
    return users



