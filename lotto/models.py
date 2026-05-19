import random

from django.db import models
from django.utils import timezone


class Guess(models.Model):
    round_num = models.IntegerField(unique=True)
    winning_numbers = models.CharField(max_length=100)
    bonus_number = models.IntegerField()
    draw_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.round_num}회 당첨번호"

    @staticmethod
    def next_round_number():
        latest = Guess.objects.order_by("-round_num").first()
        return 1 if latest is None else latest.round_num + 1

    @classmethod
    def create_draw(cls):
        numbers = random.sample(range(1, 46), 7)
        winning_numbers = sorted(numbers[:6])
        bonus_number = numbers[6]
        return cls.objects.create(
            round_num=cls.next_round_number(),
            winning_numbers=Ticket.format_numbers(winning_numbers),
            bonus_number=bonus_number,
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
        ticket_numbers = set(self.number_list())
        winning_numbers = set(guess.number_list())
        match_count = len(ticket_numbers & winning_numbers)
        has_bonus = guess.bonus_number in ticket_numbers

        if match_count == 6:
            return 1
        if match_count == 5 and has_bonus:
            return 2
        if match_count == 5:
            return 3
        if match_count == 4:
            return 4
        if match_count == 3:
            return 5
        return 0
