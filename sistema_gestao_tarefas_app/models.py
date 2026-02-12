from django.db import models
from django.contrib.auth.models import User

'''
criar uma nova tabela que nao existe no django
class NomeTabela(models.Model):
    definicoes tabela

tabelas já existentes no django:
    User: utilizadores (username, password, email, first_name e last_name)
    Group: grupos de utilizadores (ex: "Editores", "Visualizadores")
    django_session: Para o site se lembrar de quem fez login (as "sessões")
    django_admin_log: Um registo de tudo o que os administradores fazem no painel /admin
    Permission: Define o que cada utilizador pode ou não fazer (add, change, delete, view)
    AbstractUser e AbstractBaseUser: para login ser feito com email em vez de com username
'''


#define que category é uma tabela na base de dados
class Category(models.Model):
    #cria uma coluna para o nome de cada categoria, max_length é obrigatorio no django para limitar o espaco ocupado
    name = models.CharField(max_length=100)
    
    #mmm
    # alteração: quando aparece para selecionar a categoria a qual se quer associar uma tarefa aparece o nome da categoria e nao 
    # Catergory object (1) e Catergory object (2) 
    def __str__(self):
        return self.name


class Task(models.Model):
    #nome da tarefa
    name = models.CharField(max_length=100)
    #categoria da tarefa, cria uma foreign key para a tabela Category
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    #cria uma foreign key para a tabela user que já existe no django
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    #data e hora em que a tarefa começa e acanba
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    #prioridade da tarefa 1-baixa, 2-media, 3-alta
    priority = models.IntegerField(default=1)
    #alteracao: adicionar um check para marcar a tarefa como concluida
    completed = models.BooleanField(default=False)


    # alteracao: ao criar uma tarefa nao é obrigatorio preencher os campos descricao, 
    # localizacao e organizer

    #descricao da tarefa
    description = models.TextField(default='', null=True, blank=True)
    #detalhes extra
    location = models.CharField(max_length=255, default='', null=True, blank=True)
    organizer = models.CharField(max_length=100, default='', null=True, blank=True)


    # alteracao: quando aparece para selecionar a categoria a qual se quer associar uma tarefa aparece o nome da tarefa
    def __str__(self):
        return self.name
    