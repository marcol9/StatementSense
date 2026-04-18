from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def overview_view(request):
    # TODO: replace with real DB queries when transaction models are added
    context = {
        "total_spent": "$3,420.50",
        "total_spent_delta": "+4.2% vs last month",
        "remaining_budget": "$1,579.50",
        "savings_goal_label": "Dream Retreat Fund",
        "savings_goal_pct": 75,
        "savings_goal_saved": "$3,750",
        "savings_goal_target": "$5,000",
        "mint_insight": "Switching your gym pass could save $45 monthly.",
        "monthly_goal_text": "Save $500 this month to unlock your 'Wealth Wellness' badge.",
        "monthly_goal_pct": 82,
        "transactions": [
            {"name": "Brew & Co", "category": "Coffee & Dining", "amount": "-$12.50", "icon": "coffee", "color": "tertiary"},
            {"name": "The Minimalist Store", "category": "Lifestyle", "amount": "-$84.00", "icon": "shopping_bag", "color": "secondary"},
            {"name": "Zenith Yoga Studio", "category": "Wellness", "amount": "-$120.00", "icon": "fitness_center", "color": "primary"},
            {"name": "Botanical Blooms", "category": "Home", "amount": "-$45.20", "icon": "local_florist", "color": "tertiary"},
        ],
    }
    return render(request, "dashboard/overview.html", context)
