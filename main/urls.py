from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('register/', views.register_user, name="register"),
    path('login/', views.login_user, name="login"),
    path('logout/', views.logout_user, name="logout"),
    path('group/<int:id>/', views.group, name='group'),
    path('groups/joined/', views.joined_group_list, name='joined_groups'),
    path('groups/add/', views.group_add, name='group_add'),
    path('groups/join/<int:group_id>/', views.join_group, name='join_group'),
    path('group/<int:id>/expense/add/', views.expense, name="add_expense"),
    path('group/<int:id>/expense/<int:e_id>/delete/', views.delete_expense, name="delete_expense"),
    path('group/<int:group_id>/record_payment/', views.record_payment, name='record_payment'),
]