from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),

    # workspace operacije
    path('workspace/create/', views.create_workspace, name="create_workspace"),
    path('workspace/<str:id>/', views.set_workspace, name="set_workspace"),

    # visualizer plugin
    path('<str:id>', views.visualizer_plugin, name="visualizer_plugin"),
]