import io
import re

import pandas as pd
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import StatementUploadForm
from .models import Statement


def _extract_period(file_obj):
    """Read the first line of a CSV and extract a period string if present."""
    try:
        first_line = file_obj.readline().decode("utf-8-sig", errors="replace")
        file_obj.seek(0)
        match = re.search(r"PAR PERIODU[:\s]+([\d\.\-/]+)", first_line, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    except Exception:
        pass
    return ""


@login_required
def upload_view(request):
    if request.method == "POST":
        form = StatementUploadForm(request.POST, request.FILES)
        if form.is_valid():
            f = form.cleaned_data["file"]
            period = _extract_period(f)
            Statement.objects.create(
                user=request.user,
                file=f,
                original_filename=f.name,
                period=period,
                status=Statement.STATUS_COMPLETE,
            )
            return redirect("statements:upload")
    else:
        form = StatementUploadForm()

    recent = Statement.objects.filter(user=request.user)[:5]
    return render(request, "statements/upload.html", {
        "form": form,
        "recent_statements": recent,
    })


@login_required
def detail_view(request, pk):
    stmt = get_object_or_404(Statement, pk=pk)
    if stmt.user != request.user:
        raise Http404

    rows = []
    headers = []
    account_info = ""
    parse_error = None

    try:
        raw = stmt.file.read().decode("utf-8-sig", errors="replace")
        lines = [l for l in raw.splitlines() if l.strip()]

        if len(lines) < 1:
            parse_error = "The file appears to be empty."
        elif len(lines) == 1:
            df = pd.read_csv(io.StringIO(lines[0]), sep=";", dtype=str).fillna("")
            headers = list(df.columns)
        else:
            # Row 0: account info, Row 1: column headers, Rows 2+: data
            account_info = lines[0].split(";")[0].strip('"')
            body = "\n".join(lines[1:])
            df = pd.read_csv(io.StringIO(body), sep=";", dtype=str).fillna("")
            headers = list(df.columns)
            rows = df.values.tolist()
    except Exception as exc:
        parse_error = str(exc)

    # Detect date column index for client-side sorting
    date_keywords = ["date", "datums", "datum", "dat", "time", "laiks"]
    date_col_idx = -1
    for i, h in enumerate(headers):
        if any(kw in h.lower() for kw in date_keywords):
            date_col_idx = i
            break

    return render(request, "statements/detail.html", {
        "stmt": stmt,
        "account_info": account_info,
        "headers": headers,
        "rows": rows,
        "parse_error": parse_error,
        "date_col_idx": date_col_idx,
    })


@login_required
@require_POST
def delete_view(request, pk):
    stmt = get_object_or_404(Statement, pk=pk)
    if stmt.user != request.user:
        raise Http404
    stmt.file.delete(save=False)
    stmt.delete()
    return redirect("statements:upload")

