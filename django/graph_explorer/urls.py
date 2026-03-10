from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('workspace/create/', views.create_workspace, name="create_workspace"),
    path('workspace/<str:id>/', views.set_workspace, name="set_workspace"),
    path('workspace/delete/<str:id>/', views.delete_workspace, name="delete_workspace"),
    path('visualizer/<str:id>', views.visualizer_plugin, name="visualizer_plugin"),
    path('open-file/', views.open_file, name="open_file"),
    path('search-wikipedia/', views.search_wikipedia, name="search_wikipedia"),
    path('cli/', views.cli_command, name="cli_command"),
]