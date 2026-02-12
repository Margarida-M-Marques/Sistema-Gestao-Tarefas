#autenticacao e users
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

#utilidades e navegacao
from django.utils import timezone
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse

from .models import Category, Task

def is_admin(user):
    return user.is_superuser

# verifica se o user é um superuser
admin_required = user_passes_test(lambda user: user.is_superuser)

#login.html
def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request, request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            #alteracao: quando tentava fazer alguma coisa sem ser login com o
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            
            if user.is_superuser:  # se o user é superuser vai para category_list
                return redirect('category_list')
            else:  # se user é normal user vai para user_tasls_list
                return redirect('user_tasks_list')
    else:
        form = LoginForm()
        #vai procurar o ficheiro login.html na pasta sistema_gestao_tarefas_app
    return render(request, 'sistema_gestao_tarefas_app/login.html', {'form': form})

# user_tasks_list.html
# proprio do django, verifica se o user esta autenticado para ver a pagina
@login_required
def user_tasks_list(request):
    tasks = request.user.tasks.all()
    return render(request, 'sistema_gestao_tarefas_app/user_tasks_list.html', {'tasks': tasks})


# herdo a logica do django para criar utilizadores
# UserCreationForm ja valida passwords
class RegistrationForm(UserCreationForm):
    class Meta:
        #vai guardar os dados com base na tabela User
        model = User
        #definicao dos campos que vao aparecer para um user se registrar
        fields = ['username', 'password1', 'password2']


class LoginForm(AuthenticationForm):
    class Meta:
        #vai guardar os dados com base na tabela User
        model = User
        #definicao dos campos que vao aparecer para um user fazer login
        fields = ['username', 'password']

#redister.html
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # login(request, user)
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'sistema_gestao_tarefas_app/register.html', {'form': form})


def LogoutPage(request):
    logout(request)
    return redirect("login")

# Gestao de tarefas CRUD (Create, Read, Update, Delete)

#create_task.html
@login_required
@admin_required
def create_task(request):
    if request.method == 'POST':
        # recebe os dados do formulario HTML request.POST.get
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        priority = request.POST.get('priority')
        description = request.POST.get('description')
        location = request.POST.get('location')
        organizer = request.POST.get('organizer')
        assigned_to_id = request.POST.get('assigned_to')
        #vai buscar a categoria que tem o id inserido
        category = Category.objects.get(pk=category_id)
        #cria a tarefa na base de dados
        task = Task.objects.create(
            name=name,
            category=category,
            start_date=start_date,
            end_date=end_date,
            priority=priority,
            description=description,
            location=location,
            organizer=organizer,
            assigned_to_id=int(assigned_to_id)
        )

        # vai para a lista de tarefas
        return redirect('category_list')
    else:
        #recolhe os dados do servidor
        categories = Category.objects.all()
        users = User.objects.all()
        return render(request, 'sistema_gestao_tarefas_app/create_task.html', {'categories': categories, 'users': users})

#update_task.html
@login_required
@admin_required
def update_task(request, task_id):
    task = Task.objects.get(pk=task_id)
    if request.method == 'POST':
        # udpate dos dados da tarefa pelos novos dados
        task.name = request.POST.get('name')
        task.start_date = request.POST.get('start_date')
        task.end_date = request.POST.get('end_date')
        task.priority = request.POST.get('priority')
        task.description = request.POST.get('description')
        task.location = request.POST.get('location')
        task.organizer = request.POST.get('organizer')
        task.assigned_to_id = request.POST.get('assigned_to')
        task.save()
        return redirect('category_list')
    else:
        return render(request, 'sistema_gestao_tarefas_app/update_task.html', {'task': task})

@login_required
@admin_required
def delete_task(request, task_id):
    # encontra a tarefa a partir do seu id e apaga-a da base de dados
    if request.method == 'POST':
        task = Task.objects.get(id=task_id)
        task.delete()
    return redirect(reverse('category_list'))

# marcar a tarefa como concluida
def complete_task(request, task_id):
    task = Task.objects.get(pk=task_id)
    task.completed = True
    task.save()
    return redirect(request.META.get('HTTP_REFERER', 'category_list'))

#category_list.html
@login_required
@admin_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'sistema_gestao_tarefas_app/category_list.html', {'categories': categories})

# create_category.html
@login_required
@admin_required
def create_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(name=name)
        return redirect('category_list')
    return render(request, 'sistema_gestao_tarefas_app/create_category.html')


@login_required
@admin_required
def delete_category(request, category_id):
    category = Category.objects.get(pk=category_id)
    #se a categoria conter tarefas, nao deixa apagar a categoria e envia 
    # uma mensagem de erro, para que nao fiquem tarefas sem categoria associada
    if category.task_set.exists():
        messages.error(
            request, "You cannot delete this category as it contains tasks.")
    else:
        category.delete()
        messages.success(request, "Category deleted successfully.")
    return redirect('category_list')

# category_tasks.html
@login_required
@admin_required
def category_tasks(request, category_id):
    #se tentar aceder a uma pagina que nao existe mostra a pagina de erro
    category = get_object_or_404(Category, pk=category_id)
    tasks = category.task_set.all()
    return render(request, 'sistema_gestao_tarefas_app/category_tasks.html', {'category': category, 'tasks': tasks})

#task_chart.html
@login_required
@admin_required
def task_chart(request):
    categories = Category.objects.all()
    pending_counts = {}
    for category in categories:
        #cria o dicionario pending_counts onde conta quantas tarefas por começar 
        #existem por categoria
        pending_counts[category.name] = Task.objects.filter(
            category=category,
            start_date__gt=timezone.now()
        ).count()
    return render(request, 'sistema_gestao_tarefas_app/task_chart.html', {'pending_counts': pending_counts})