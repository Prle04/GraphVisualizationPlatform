from django.shortcuts import render


def index(request):
    return render(request, 'index.html', {'title': 'Index', 'datasource_plugins': []})
