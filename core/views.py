
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models.deletion import ProtectedError

from .models import (
    Asset,
    AssetCategory,
    AssetAssignment,
    AssetService,
    AssetDamage,
    Employee,
    Department
)

from .forms import (
    EmployeeForm,
    DepartmentForm,
    AssetForm,
    AssetCategoryForm,
    AssetAssignmentForm,
    AssetServiceForm,
    AssetDamageForm
)


# ==============================
# DASHBOARD
# ==============================

@login_required
def dashboard(request):

    total_assets = Asset.objects.count()
    total_employees = Employee.objects.count()

    available_assets = Asset.objects.filter(status='Available').count()
    assigned_assets = Asset.objects.filter(status='Assigned').count()
    service_assets = Asset.objects.filter(status='Under Service').count()
    damaged_assets = Asset.objects.filter(status='Damaged').count()

    categories = AssetCategory.objects.annotate(
        total=Count('asset')
    ).order_by('name')

    category_labels = [category.name for category in categories]
    category_counts = [category.total for category in categories]

    recent_assignments = AssetAssignment.objects.select_related(
        'asset', 'employee'
    ).order_by('-assigned_date')[:5]

    recent_services = AssetService.objects.select_related(
        'asset'
    ).order_by('-service_date')[:5]

    recent_damages = AssetDamage.objects.select_related(
        'asset'
    ).order_by('-reported_date')[:5]

    context = {
        'total_assets': total_assets,
        'total_employees': total_employees,
        'available_assets': available_assets,
        'assigned_assets': assigned_assets,
        'service_assets': service_assets,
        'damaged_assets': damaged_assets,
        'category_labels': category_labels,
        'category_counts': category_counts,
        'recent_assignments': recent_assignments,
        'recent_services': recent_services,
        'recent_damages': recent_damages,
    }

    return render(request, 'dashboard.html', context)


# ==============================
# EMPLOYEE MANAGEMENT
# ==============================

@login_required
def employee_list(request):
    employees = Employee.objects.all()

    return render(request, 'employee_list.html', {
        'employees': employees
    })


@login_required
def add_employee(request):

    if request.method == 'POST':
        form = EmployeeForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('employee_list')

    else:
        form = EmployeeForm()

    return render(request, 'add_employee.html', {
        'form': form
    })


@login_required
def edit_employee(request, id):

    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)

        if form.is_valid():
            form.save()
            return redirect('employee_list')

    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'edit_employee.html', {
        'form': form,
        'employee': employee
    })


@login_required
def delete_employee(request, id):

    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')

    return render(request, 'delete_employee.html', {
        'employee': employee
    })


# ==============================
# DEPARTMENT MANAGEMENT
# ==============================

@login_required
def department_list(request):
    departments = Department.objects.all()

    return render(request, 'department_list.html', {
        'departments': departments
    })


@login_required
def add_department(request):

    if request.method == 'POST':
        form = DepartmentForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Department added successfully.')
            return redirect('department_list')

    else:
        form = DepartmentForm()

    return render(request, 'add_department.html', {
        'form': form
    })


@login_required
def edit_department(request, id):

    department = get_object_or_404(Department, id=id)

    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)

        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully.')
            return redirect('department_list')

    else:
        form = DepartmentForm(instance=department)

    return render(request, 'edit_department.html', {
        'form': form,
        'department': department
    })


@login_required
def delete_department(request, id):

    department = get_object_or_404(Department, id=id)

    if request.method == 'POST':
        try:
            department.delete()
            messages.success(request, 'Department deleted successfully.')

        except ProtectedError:
            messages.error(
                request,
                'This Department is being used by Employees or Assets.'
            )

        return redirect('department_list')

    return render(request, 'delete_department.html', {
        'department': department
    })


# ==============================
# ASSET CATEGORY
# ==============================

@login_required
def category_list(request):
    categories = AssetCategory.objects.all()

    return render(request, 'category_list.html', {
        'categories': categories
    })


@login_required
def add_category(request):

    if request.method == 'POST':
        form = AssetCategoryForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('category_list')

    else:
        form = AssetCategoryForm()

    return render(request, 'add_category.html', {
        'form': form
    })


@login_required
def edit_category(request, id):

    category = get_object_or_404(AssetCategory, id=id)

    if request.method == 'POST':
        form = AssetCategoryForm(request.POST, instance=category)

        if form.is_valid():
            form.save()
            return redirect('category_list')

    else:
        form = AssetCategoryForm(instance=category)

    return render(request, 'edit_category.html', {
        'form': form
    })


@login_required
def delete_category(request, id):

    category = get_object_or_404(AssetCategory, id=id)

    if request.method == 'POST':
        try:
            category.delete()

        except ProtectedError:
            messages.error(
                request,
                'This category is being used by assets.'
            )

        return redirect('category_list')

    return render(request, 'delete_category.html', {
        'category': category
    })


# ==============================
# ASSET MANAGEMENT
# ==============================

@login_required
def asset_list(request):

    assets = Asset.objects.select_related(
        'category', 'department'
    ).all()

    return render(request, 'asset_list.html', {
        'assets': assets
    })


@login_required
def add_asset(request):

    if request.method == 'POST':
        form = AssetForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('asset_list')

    else:
        form = AssetForm()

    return render(request, 'add_asset.html', {
        'form': form
    })


@login_required
def edit_asset(request, id):

    asset = get_object_or_404(Asset, id=id)

    if request.method == 'POST':
        form = AssetForm(request.POST, instance=asset)

        if form.is_valid():
            form.save()
            return redirect('asset_list')

    else:
        form = AssetForm(instance=asset)

    return render(request, 'edit_asset.html', {
        'form': form
    })


@login_required
def delete_asset(request, id):

    asset = get_object_or_404(Asset, id=id)

    if request.method == 'POST':
        try:
            asset.delete()

        except ProtectedError:
            messages.error(
                request,
                'This asset has related history and cannot be deleted.'
            )

        return redirect('asset_list')

    return render(request, 'delete_asset.html', {
        'asset': asset
    })


# ==============================
# ASSET ASSIGNMENT MANAGEMENT
# ==============================

@login_required
def assignment_list(request):

    assignments = AssetAssignment.objects.select_related(
        'asset', 'employee'
    ).order_by('-assigned_date')

    return render(request, 'assignment_list.html', {
        'assignments': assignments
    })


@login_required
def add_assignment(request):

    if request.method == 'POST':
        form = AssetAssignmentForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Asset assigned successfully.')
            return redirect('assignment_list')

    else:
        form = AssetAssignmentForm()

    return render(request, 'add_assignment.html', {
        'form': form
    })


@login_required
def return_asset(request, id):

    assignment = get_object_or_404(AssetAssignment, id=id)

    if assignment.return_date:
        messages.error(request, 'This asset has already been returned.')
        return redirect('assignment_list')

    if request.method == 'POST':
        return_date = request.POST.get('return_date')

        if return_date:
            assignment.return_date = return_date
            assignment.save()

            messages.success(request, 'Asset returned successfully.')
            return redirect('assignment_list')

        messages.error(request, 'Please select a return date.')

    return render(request, 'return_asset.html', {
        'assignment': assignment
    })


# ==============================
# ASSET SERVICING MANAGEMENT
# ==============================

@login_required
def service_list(request):

    services = AssetService.objects.select_related(
        'asset'
    ).order_by('-service_date')

    return render(request, 'service_list.html', {
        'services': services
    })


@login_required
def add_service(request):

    if request.method == 'POST':
        form = AssetServiceForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Service record added successfully.')
            return redirect('service_list')

    else:
        form = AssetServiceForm()

    return render(request, 'add_service.html', {
        'form': form
    })


@login_required
def edit_service(request, id):

    service = get_object_or_404(AssetService, id=id)

    if request.method == 'POST':
        form = AssetServiceForm(request.POST, instance=service)

        if form.is_valid():
            form.save()
            messages.success(request, 'Service record updated successfully.')
            return redirect('service_list')

    else:
        form = AssetServiceForm(instance=service)

    return render(request, 'edit_service.html', {
        'form': form,
        'service': service
    })


# ==============================
# ASSET DAMAGE MANAGEMENT
# ==============================

@login_required
def damage_list(request):

    damages = AssetDamage.objects.select_related(
        'asset'
    ).order_by('-reported_date')

    return render(request, 'damage_list.html', {
        'damages': damages
    })


@login_required
def add_damage(request):

    if request.method == 'POST':
        form = AssetDamageForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Damage report added successfully.')
            return redirect('damage_list')

    else:
        form = AssetDamageForm()

    return render(request, 'add_damage.html', {
        'form': form
    })


@login_required
def edit_damage(request, id):

    damage = get_object_or_404(AssetDamage, id=id)

    if request.method == 'POST':
        form = AssetDamageForm(request.POST, instance=damage)

        if form.is_valid():
            form.save()
            messages.success(request, 'Damage record updated successfully.')
            return redirect('damage_list')

    else:
        form = AssetDamageForm(instance=damage)

    return render(request, 'edit_damage.html', {
        'form': form,
        'damage': damage
    })


# ==============================
# REPORTS MANAGEMENT
# ==============================

@login_required
def reports(request):

    assets = Asset.objects.select_related(
        'category', 'department'
    ).all()

    assignments = AssetAssignment.objects.select_related(
        'asset', 'employee'
    ).order_by('-assigned_date')

    services = AssetService.objects.select_related(
        'asset'
    ).order_by('-service_date')

    damages = AssetDamage.objects.select_related(
        'asset'
    ).order_by('-reported_date')

    context = {
        'assets': assets,
        'assignments': assignments,
        'services': services,
        'damages': damages,
        'total_assets': assets.count(),
        'total_assignments': assignments.count(),
        'total_services': services.count(),
        'total_damages': damages.count(),
    }

    return render(request, 'reports.html', context)
