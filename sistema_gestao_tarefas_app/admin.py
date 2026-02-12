from django.contrib import admin

from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


# tabela
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    # campos que vao aparecer na lista completa ou quando procurarmos por uma certa tarefa 
    list_display = ('name', 'category', 'start_date', 'end_date', 'priority')
    # em que campos o django faz a pesquisa
    list_filter = ('category', 'priority')
    # encontra a palavra inserida para pesquisa num destes campos, se encontrar a tarefa aparece no resultado
    search_fields = ('name', 'category__name', 'description', 'location', 'organizer')