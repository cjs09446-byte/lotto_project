from django.test import TestCase
from django.urls import reverse

from .models import Guess, Ticket


class TicketModelTests(TestCase):
    def test_manual_number_validation_rejects_duplicates(self):
        with self.assertRaises(ValueError):
            Ticket.validate_number_list([1, 1, 2, 3, 4, 5])

    def test_manual_number_validation_rejects_out_of_range_numbers(self):
        with self.assertRaises(ValueError):
            Ticket.validate_number_list([1, 2, 3, 4, 5, 46])

    def test_rank_evaluation_uses_simple_three_rank_rule(self):
        guess = Guess.objects.create(
            round_num=1,
            winning_numbers="1, 2, 3, 4, 5, 6",
        )
        first = Ticket.objects.create(user_name="first", numbers="1, 2, 3, 4, 5, 6")
        second = Ticket.objects.create(user_name="second", numbers="1, 2, 3, 4, 5, 7")
        third = Ticket.objects.create(user_name="third", numbers="1, 2, 3, 4, 10, 11")
        loser = Ticket.objects.create(user_name="loser", numbers="1, 2, 3, 10, 11, 12")

        self.assertEqual(first.evaluate_rank(guess), 1)
        self.assertEqual(second.evaluate_rank(guess), 2)
        self.assertEqual(third.evaluate_rank(guess), 3)
        self.assertEqual(loser.evaluate_rank(guess), 0)

    def test_draw_evaluates_undrawn_tickets(self):
        guess = Guess.objects.create(
            round_num=1,
            winning_numbers="1, 2, 3, 4, 5, 6",
        )
        ticket = Ticket.objects.create(user_name="buyer", numbers="1, 2, 3, 4, 5, 6")

        evaluated_count = guess.evaluate_tickets()
        ticket.refresh_from_db()

        self.assertEqual(evaluated_count, 1)
        self.assertEqual(ticket.draw, guess)
        self.assertEqual(ticket.rank, 1)


class TicketViewTests(TestCase):
    def test_buy_manual_ticket(self):
        response = self.client.post(
            reverse("buy_lotto"),
            {"user_name": "buyer", "manual_numbers": "1, 2, 3, 4, 5, 6"},
        )

        self.assertRedirects(response, reverse("index"))
        self.assertTrue(Ticket.objects.filter(user_name="buyer", is_auto=False).exists())

    def test_buy_rejects_invalid_manual_ticket(self):
        response = self.client.post(
            reverse("buy_lotto"),
            {"user_name": "buyer", "manual_numbers": "1, 1, 3, 4, 5, 6"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Ticket.objects.count(), 0)
