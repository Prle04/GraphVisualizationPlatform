from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('<str:id>', views.visualizer_plugin, name="visualizer_plugin"),
]