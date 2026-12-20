
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Employee Management
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.add_employee, name='add_employee'),
    path('employees/edit/<int:id>/', views.edit_employee, name='edit_employee'),
    path('employees/delete/<int:id>/', views.delete_employee, name='delete_employee'),

    # Department Management
    path('departments/', views.department_list, name='department_list'),
    path('departments/add/', views.add_department, name='add_department'),
    path('departments/edit/<int:id>/', views.edit_department, name='edit_department'),
    path('departments/delete/<int:id>/', views.delete_department, name='delete_department'),

    # Asset Category Management
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    path('categories/edit/<int:id>/', views.edit_category, name='edit_category'),
    path('categories/delete/<int:id>/', views.delete_category, name='delete_category'),

    # Asset Management
    path('assets/', views.asset_list, name='asset_list'),
    path('assets/add/', views.add_asset, name='add_asset'),
    path('assets/edit/<int:id>/', views.edit_asset, name='edit_asset'),
    path('assets/delete/<int:id>/', views.delete_asset, name='delete_asset'),

    # Asset Assignment
    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/add/', views.add_assignment, name='add_assignment'),
    path('assignments/return/<int:id>/', views.return_asset, name='return_asset'),

    # Asset Servicing
    path('servicing/', views.service_list, name='service_list'),
    path('servicing/add/', views.add_service, name='add_service'),
    path('servicing/edit/<int:id>/', views.edit_service, name='edit_service'),

    # Asset Damage Management
    path('damages/', views.damage_list, name='damage_list'),
    path('damages/add/', views.add_damage, name='add_damage'),
    path('damages/edit/<int:id>/', views.edit_damage, name='edit_damage'),

    # Asset Reports
    path('reports/', views.reports, name='reports'),
]
