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
    path('search/apply/', views.apply_search, name="apply_search"),
    path('search/clear/', views.clear_search, name="clear_search"),
    path('search/remove/', views.remove_search, name="remove_search"),
    path('filter/add/', views.add_filter, name="add_filter"),
    path('filter/remove/', views.remove_filter, name="remove_filter"),
    path('filter/clear/', views.clear_filters, name="clear_filters"),
    path('graph/clear/', views.clear_graph, name="clear_graph"),
    path('cli/', views.cli_command, name="cli_command"),
]