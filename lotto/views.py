from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Guess, Ticket


def index(request):
    tickets = Ticket.objects.all().order_by("-created_at")
    latest_guess = Guess.objects.order_by("-round_num").first()
    return render(
        request,
        "lotto/index.html",
        {"tickets": tickets, "latest_guess": latest_guess},
    )


def buy_lotto(request):
    if request.method == "POST":
        user_name = request.POST.get("user_name", "Anonymous").strip() or "Anonymous"
        manual_numbers = request.POST.get("manual_numbers", "").strip()

        try:
            if manual_numbers:
                numbers = Ticket.parse_numbers(manual_numbers)
                Ticket.validate_number_list(numbers)
                is_auto = False
            else:
                numbers = Ticket.generate_number_list()
                is_auto = True
        except ValueError as error:
            messages.error(request, str(error))
            return render(request, "lotto/buy.html")

        Ticket.objects.create(
            user_name=user_name,
            numbers=Ticket.format_numbers(sorted(numbers)),
            is_auto=is_auto,
        )
        messages.success(request, "복권 구매가 완료되었습니다.")
        return redirect("index")

    return render(request, "lotto/buy.html")


def check_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    return render(request, "lotto/check.html", {"ticket": ticket})


@staff_member_required
def draw_lotto(request):
    if request.method == "POST":
        guess = Guess.create_draw()
        evaluated_count = guess.evaluate_tickets()
        messages.success(
            request,
            f"{guess.round_num}회 추첨 완료: {evaluated_count}건의 구매 내역을 판정했습니다.",
        )
        return redirect("admin_results")

    undrawn_count = Ticket.objects.filter(draw__isnull=True).count()
    latest_guess = Guess.objects.order_by("-round_num").first()
    return render(
        request,
        "lotto/draw.html",
        {"undrawn_count": undrawn_count, "latest_guess": latest_guess},
    )


@staff_member_required
def admin_results(request):
    guesses = Guess.objects.all().order_by("-round_num")
    tickets = Ticket.objects.select_related("draw").all().order_by("-created_at")
    return render(
        request,
        "lotto/admin_results.html",
        {"guesses": guesses, "tickets": tickets},
    )
