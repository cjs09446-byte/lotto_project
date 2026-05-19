from django.contrib import admin
from .models import Ticket, Guess


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("user_name", "numbers", "is_auto", "draw", "rank", "created_at")
    list_filter = ("is_auto", "rank", "draw")
    search_fields = ("user_name", "numbers")


@admin.register(Guess)
class GuessAdmin(admin.ModelAdmin):
    list_display = ("round_num", "winning_numbers", "bonus_number", "draw_date")
    ordering = ("-round_num",)
