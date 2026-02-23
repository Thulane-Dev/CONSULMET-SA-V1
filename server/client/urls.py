
from django.urls import path
from .import views

urlpatterns = [
    path('', views.IndexView, name='index'),
    path('team/<uuid:uuid>/<str:slug>', views.TeamDetailsView, name='team_card'),
    path("team/<uuid:uuid>/download-card/",
         views.download_business_card, name="download_card"),
    path("card-preview/<uuid:uuid>",
         views.BusinessCardPreview, name="card-preview"),
    # main search
    path('search', views.MainSearchView, name='search'),

]
