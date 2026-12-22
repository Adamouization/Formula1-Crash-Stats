import csv
import json
from functools import lru_cache
from pathlib import Path

from django.http import Http404, HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_safe

DATA = Path(__file__).with_name("data")


@lru_cache(maxsize=2)
def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


@require_safe
def explorer(request):
    archive = load("summary")
    seasons = archive["seasons"]
    totals = {k: f"{sum(s[k] for s in seasons):,}" for k in ("races", "dnf", "crashes")}
    rows = [{**s, "average": s["dnf"] / s["races"]} for s in seasons]
    return render(request, "index.html", {**archive, "seasons": rows, "totals": totals})


@require_safe
def season(request, year):
    records = load("details").get(str(year))
    if records is None:
        raise Http404
    return JsonResponse({"year": year, "records": records})


@require_safe
def download(request):
    seasons = load("summary")["seasons"]
    first, last = seasons[0]["year"], seasons[-1]["year"]
    try:
        start = int(request.GET.get("from", first))
        end = int(request.GET.get("to", last))
        if not first <= start <= end <= last:
            raise ValueError
    except ValueError:
        return HttpResponseBadRequest("Invalid season range")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="dnf-{start}-{end}.csv"'
    writer = csv.DictWriter(response, fieldnames=seasons[0].keys())
    writer.writeheader()
    writer.writerows(s for s in seasons if start <= s["year"] <= end)
    return response
