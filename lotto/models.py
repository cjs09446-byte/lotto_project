import random

from django.db import models
from django.utils import timezone


class Guess(models.Model):
    round_num = models.IntegerField(unique=True)
    winning_numbers = models.CharField(max_length=100)
    draw_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.round_num}회 추첨 결과"

    @staticmethod
    def next_round_number():
        latest = Guess.objects.order_by("-round_num").first()
        return 1 if latest is None else latest.round_num + 1

    @classmethod
    def create_draw(cls):
        winning_numbers = Ticket.generate_number_list()
        return cls.objects.create(
            round_num=cls.next_round_number(),
            winning_numbers=Ticket.format_numbers(winning_numbers),
        )

    def number_list(self):
        return Ticket.parse_numbers(self.winning_numbers)

    def evaluate_tickets(self):
        tickets = Ticket.objects.filter(draw__isnull=True)
        for ticket in tickets:
            ticket.rank = ticket.evaluate_rank(self)
            ticket.draw = self
            ticket.save(update_fields=["rank", "draw"])
        return tickets.count()


class Ticket(models.Model):
    user_name = models.CharField(max_length=100)
    numbers = models.CharField(max_length=100)
    is_auto = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    rank = models.IntegerField(default=0)
    draw = models.ForeignKey(
        Guess,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="tickets",
    )

    def __str__(self):
        return f"{self.user_name} - {self.numbers}"

    @staticmethod
    def generate_number_list():
        return sorted(random.sample(range(1, 46), 6))

    @staticmethod
    def format_numbers(numbers):
        return ", ".join(map(str, numbers))

    @staticmethod
    def parse_numbers(value):
        normalized = value.replace(",", " ")
        return [int(number) for number in normalized.split()]

    @staticmethod
    def validate_number_list(numbers):
        if len(numbers) != 6:
            raise ValueError("로또 번호는 6개를 입력해야 합니다.")
        if len(set(numbers)) != 6:
            raise ValueError("중복된 번호는 입력할 수 없습니다.")
        if any(number < 1 or number > 45 for number in numbers):
            raise ValueError("번호는 1부터 45 사이여야 합니다.")

    def generate_numbers(self):
        self.numbers = self.format_numbers(self.generate_number_list())

    def number_list(self):
        return self.parse_numbers(self.numbers)

    def evaluate_rank(self, guess):
        match_count = len(set(self.number_list()) & set(guess.number_list()))

        if match_count == 6:
            return 1
        if match_count == 5:
            return 2
        if match_count == 4:
            return 3
        return 0
