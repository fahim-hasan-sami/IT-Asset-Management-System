
from django.contrib import admin
from .models import (
    Department,
    Employee,
    AssetCategory,
    Asset,
    AssetAssignment,
    AssetService,
    AssetDamage
)

admin.site.register(Department)
admin.site.register(Employee)
admin.site.register(AssetCategory)
admin.site.register(Asset)
admin.site.register(AssetAssignment)
admin.site.register(AssetService)
admin.site.register(AssetDamage)
