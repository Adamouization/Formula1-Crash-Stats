from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.explorer),
    path("index", RedirectView.as_view(url="/")),
    path("api/seasons/<int:year>/", views.season),
    path("seasons.csv", views.download),
    *[path(page, RedirectView.as_view(url="/#methodology")) for page in ("about", "privacy", "help")],
]
