import hashlib
import io
import json
from collections import defaultdict

import pandas as pd
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from statements.models import Statement

from .models import CategoryOverride, MerchantRule

# ---------------------------------------------------------------------------
# Category definitions
# ---------------------------------------------------------------------------

CATEGORIES = [
    {
        "name": "Groceries",
        "icon": "local_grocery_store",
        "color_class": {"bg": "bg-tertiary-container", "text": "text-tertiary", "bar": "bg-tertiary"},
        "keywords": [
            "rimi", "maxima", "lidl", "top!", "mego", "vynoteka", "stockmann",
            "prisma", "elvi", "narvesen", "aibe",
        ],
    },
    {
        "name": "Food & Dining",
        "icon": "restaurant",
        "color_class": {"bg": "bg-error-container", "text": "text-error", "bar": "bg-error"},
        "keywords": [
            "coffee", "cafe", "café", "restaurant", "restorans", "food", "dining",
            "brew", "pizza", "burger", "sushi", "grill", "bakery", "bistro",
            "diner", "eatery", "kebab", "lunch", "snack",
            "lido", "wolt", "bolt food", "foodout", "hesburger", "picu",
            "anatolia", "gustavs", "gustavbekereja", "mcdonalds",
        ],
    },
    {
        "name": "Home",
        "icon": "home",
        "color_class": {"bg": "bg-secondary-container", "text": "text-secondary", "bar": "bg-secondary"},
        "keywords": [
            "ikea", "ikea latvia", "ikea latvia-veikals", "drogas", "telenet",
        ],
    },
    {
        "name": "Shopping",
        "icon": "shopping_bag",
        "color_class": {"bg": "bg-secondary-container", "text": "text-secondary", "bar": "bg-secondary"},
        "keywords": [
            "amazon", "store", "shop", "mart", "zara", "h&m",
            "mall", "retail", "boutique", "market", "ebay", "aliexpress",
            "depo", "k-senukai", "temu", "forevers", "gramatnica",
            "kumode", "veikals", "stockmann", "elkor", "photopoint",
        ],
    }, 
    {
        "name": "Health",
        "icon": "health_and_safety",
        "color_class": {"bg": "bg-primary-container", "text": "text-primary", "bar": "bg-primary"},
        "keywords": [
            "apotheka", "benu", "mēness aptieka", "aptieka",
            "pharmacy", "pharmacie",
        ],
    },
    {
        "name": "Travel",
        "icon": "flight",
        "color_class": {"bg": "bg-tertiary-container", "text": "text-tertiary", "bar": "bg-tertiary"},
        "keywords": [
            "airbnb", "booking.com", "booking", "hotel", "hostel",
            "expedia", "trivago", "trip.com", "airbaltic", "ryanair",
            "wizz", "easyjet", "flixbus", "flight", "airline",
        ],
    },
    {
        "name": "Transport",
        "icon": "directions_car",
        "color_class": {"bg": "bg-surface-container-high", "text": "text-on-surface-variant", "bar": "bg-outline"},
        "keywords": [
            "uber", "lyft", "taxi", "transport", "fuel", "petrol",
            "parking", "bus", "train", "metro",
            "transit", "toll",
            "bolt.eu", "bolt", "circle k", "virši", "neste", "goto",
            "auto maz", "autostāvvieta",
        ],
    },
    {
        "name": "Entertainment",
        "icon": "movie",
        "color_class": {"bg": "bg-secondary-container", "text": "text-secondary-dim", "bar": "bg-secondary-dim"},
        "keywords": [
            "netflix", "spotify", "cinema", "movie", "game", "entertainment",
            "theatre", "theater", "concert", "museum", "steam", "playstation",
            "xbox", "disney", "apple.com", "google", "panorama",
        ],
    },
    {
        "name": "Investments",
        "icon": "trending_up",
        "color_class": {"bg": "bg-tertiary-container", "text": "text-tertiary-dim", "bar": "bg-tertiary-dim"},
        "keywords": [
            "trading 212", "etoro", "degiro", "lightyear", "mintos",
            "revolut invest", "interactive brokers",
        ],
    },
    {
        "name": "Other",
        "icon": "category",
        "color_class": {"bg": "bg-surface-container", "text": "text-on-surface-variant", "bar": "bg-outline-variant"},
        "keywords": [],
    },
]

_NAME_TO_META = {c["name"]: c for c in CATEGORIES}


def _categorize(description: str) -> str:
    desc_lower = description.lower()
    for cat in CATEGORIES[:-1]:  # skip "Other" catch-all
        for kw in cat["keywords"]:
            if kw in desc_lower:
                return cat["name"]
    return "Other"


# ---------------------------------------------------------------------------
# CSV parsing
# ---------------------------------------------------------------------------

def _parse_transactions(stmt):
    """Return list of (description: str, amount: float) for the statement."""
    results = []
    try:
        raw = stmt.file.read().decode("utf-8-sig", errors="replace")
        try:
            stmt.file.seek(0)
        except Exception:
            pass

        first_line = raw.split("\n")[0]
        sep = ";" if first_line.count(";") > first_line.count(",") else ","

        lines = [l for l in raw.splitlines() if l.strip()]
        if not lines:
            return []

        # SEB Latvia format: first row contains account info with "PERIODU"
        if "PERIODU" in lines[0].upper():
            body = "\n".join(lines[1:])
        else:
            body = "\n".join(lines)

        df = pd.read_csv(io.StringIO(body), sep=sep, dtype=str).fillna("")

        # Find description column
        desc_col = None
        for kw in ["description", "beneficiary", "nosaukum", "details", "apraksts", "name", "merchant", "info"]:
            matches = [c for c in df.columns if kw in c.lower()]
            if matches:
                desc_col = matches[0]
                break
        if desc_col is None and len(df.columns) > 1:
            desc_col = df.columns[1]

        # Find amount column (pure numeric amount, avoid sign/type columns)
        amount_col = None
        for kw in ["amount", "summa", "sum", "value"]:
            matches = [c for c in df.columns if kw in c.lower()]
            if matches:
                amount_col = matches[0]
                break
        if amount_col is None and len(df.columns) > 2:
            amount_col = df.columns[2]

        # Find debit/credit sign column (SEB Latvia: "DEBETS/ KREDĪTS" → D or C)
        sign_col = None
        for kw in ["debets", "debet", "d/c", "dr/cr", "credit/debit", "type"]:
            matches = [c for c in df.columns if kw in c.lower()]
            if matches:
                sign_col = matches[0]
                break

        # Find date column
        date_col = None
        for kw in ["date", "datums", "datum", "dat", "time", "laiks"]:
            matches = [c for c in df.columns if kw in c.lower()]
            if matches:
                date_col = matches[0]
                break

        if desc_col is None or amount_col is None:
            return []

        # Find transaction ID column
        tx_id_col = None
        for kw in ["transakcij", "transaction", "reference", "id"]:
            matches = [c for c in df.columns if kw in c.lower()]
            if matches:
                tx_id_col = matches[0]
                break

        for _, row in df.iterrows():
            desc = str(row[desc_col]).strip()
            if not desc or desc == "nan":
                continue
            amt_raw = str(row[amount_col]).replace(" ", "").replace(",", ".")
            try:
                amount = float(amt_raw)
            except ValueError:
                continue

            # Apply debit/credit sign: D = expense (negative), C = income (positive)
            if sign_col:
                sign = str(row[sign_col]).strip().upper()
                if sign == "D":
                    amount = -abs(amount)
                elif sign == "C":
                    amount = abs(amount)

            if tx_id_col:
                tx_id = str(row[tx_id_col]).strip()
            else:
                tx_id = ""
            # Fallback: hash of description + amount so every row has a stable ID
            if not tx_id or tx_id == "nan":
                raw = f"{stmt.pk}:{desc}:{amount}"
                tx_id = hashlib.sha1(raw.encode()).hexdigest()[:16]

            # Parse date
            date_val = None
            date_str = ""
            if date_col:
                raw_date = str(row[date_col]).strip()
                for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
                    try:
                        from datetime import datetime
                        date_val = datetime.strptime(raw_date, fmt).date()
                        date_str = date_val.strftime("%d %b %Y")
                        break
                    except ValueError:
                        continue
                if not date_val:
                    date_str = raw_date  # fall back to raw string

            results.append((desc, amount, tx_id, date_val, date_str))
    except Exception:
        pass
    return results


# ---------------------------------------------------------------------------
# View
# ---------------------------------------------------------------------------

@login_required
def overview_view(request):
    statements = Statement.objects.filter(user=request.user)

    selected_pk = None
    raw_pk = request.GET.get("period")
    if raw_pk:
        try:
            selected_pk = int(raw_pk)
        except (ValueError, TypeError):
            selected_pk = None

    stmts_to_parse = statements.filter(pk=selected_pk) if selected_pk else statements

    # Load all overrides + merchant rules for this user in one query each
    overrides = dict(
        CategoryOverride.objects.filter(user=request.user).values_list("transaction_id", "category")
    )
    merchant_rules = dict(
        MerchantRule.objects.filter(user=request.user).values_list("merchant", "category")
    )

    cat_totals: dict = defaultdict(lambda: {"amount": 0.0, "count": 0})
    all_transactions = []

    for stmt in stmts_to_parse:
        for desc, amount, tx_id, date_val, date_str in _parse_transactions(stmt):
            if amount >= 0:
                continue  # skip incoming / zero
            # Priority: per-transaction override > merchant rule > keyword matching
            merchant_key = desc.upper()
            cat_name = (
                overrides.get(tx_id)
                or merchant_rules.get(merchant_key)
                or _categorize(desc)
            )
            cat_totals[cat_name]["amount"] += abs(amount)
            cat_totals[cat_name]["count"] += 1
            meta = _NAME_TO_META.get(cat_name, CATEGORIES[-1])
            all_transactions.append(
                {
                    "description": desc,
                    "amount": amount,
                    "amount_display": f"\u2212{abs(amount):.2f}",
                    "category": cat_name,
                    "overridden": tx_id in overrides or merchant_key in merchant_rules,
                    "tx_id": tx_id,
                    "merchant": merchant_key,
                    "date_val": date_val,
                    "date_display": date_str,
                    "icon": meta["icon"],
                    "color_class": meta["color_class"],
                }
            )

    # Sort by date descending (most recent first); undated rows go to the end
    all_transactions.sort(
        key=lambda t: t["date_val"] or __import__("datetime").date.min,
        reverse=True,
    )

    total_spent = sum(v["amount"] for v in cat_totals.values())
    total_transactions = sum(v["count"] for v in cat_totals.values())

    categories_data = []
    for name, data in sorted(cat_totals.items(), key=lambda x: -x[1]["amount"]):
        meta = _NAME_TO_META.get(name, CATEGORIES[-1])
        pct = round(data["amount"] / total_spent * 100) if total_spent > 0 else 0
        categories_data.append(
            {
                "name": name,
                "icon": meta["icon"],
                "color_class": meta["color_class"],
                "amount": data["amount"],
                "amount_display": f"{data['amount']:.2f}",
                "count": data["count"],
                "pct": pct,
            }
        )

    top_category = categories_data[0]["name"] if categories_data else "\u2014"

    # Ensure every non-Other category always appears in the breakdown (even at 0)
    existing_names = {c["name"] for c in categories_data}
    for cat in CATEGORIES[:-1]:  # exclude catch-all "Other"
        if cat["name"] not in existing_names:
            categories_data.append(
                {
                    "name": cat["name"],
                    "icon": cat["icon"],
                    "color_class": cat["color_class"],
                    "amount": 0.0,
                    "amount_display": "0.00",
                    "count": 0,
                    "pct": 0,
                }
            )

    return render(
        request,
        "categories/overview.html",
        {
            "statements": statements,
            "selected_pk": selected_pk,
            "total_spent": f"{total_spent:.2f}",
            "total_transactions": total_transactions,
            "top_category": top_category,
            "categories": categories_data,
            "transactions": all_transactions,
            "category_names": [c["name"] for c in CATEGORIES],
        },
    )


@login_required
@require_POST
def set_category_view(request):
    try:
        body = json.loads(request.body)
        tx_id = str(body["tx_id"]).strip()
        category = str(body["category"]).strip()
    except (KeyError, ValueError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid payload"}, status=400)

    if not tx_id:
        return JsonResponse({"error": "Missing tx_id"}, status=400)

    valid_names = {c["name"] for c in CATEGORIES}
    if category not in valid_names:
        return JsonResponse({"error": "Unknown category"}, status=400)

    merchant = str(body.get("merchant", "")).strip().upper()

    CategoryOverride.objects.update_or_create(
        user=request.user,
        transaction_id=tx_id,
        defaults={"category": category},
    )
    # Save merchant rule so all transactions from this merchant use this category
    if merchant:
        MerchantRule.objects.update_or_create(
            user=request.user,
            merchant=merchant,
            defaults={"category": category},
        )
    return JsonResponse({"ok": True, "category": category})
