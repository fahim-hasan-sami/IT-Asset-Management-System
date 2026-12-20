
from django.db import models
from django.core.exceptions import ValidationError


# ==============================
# DEPARTMENT
# ==============================

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ==============================
# EMPLOYEE
# ==============================


class Employee(models.Model):
    employee_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    designation = models.CharField(max_length=100, blank=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT
    )

    def __str__(self):
        return self.name



# ==============================
# ASSET CATEGORY
# ==============================

class AssetCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ==============================
# ASSET
# ==============================

class Asset(models.Model):

    ASSET_TYPES = [
        ('Infrastructure', 'Infrastructure'),
        ('Personal', 'Personal'),
    ]

    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Assigned', 'Assigned'),
        ('Under Service', 'Under Service'),
        ('Damaged', 'Damaged'),
        ('Retired', 'Retired'),
    ]

    asset_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)

    category = models.ForeignKey(
        AssetCategory,
        on_delete=models.PROTECT
    )

    asset_type = models.CharField(
        max_length=20,
        choices=ASSET_TYPES
    )

    serial_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        unique=True
    )

    purchase_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Available'
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        blank=True,
        null=True
    )

    location = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.asset_code + " - " + self.name

    # CENTRAL STATUS MANAGEMENT

    def update_status(self):

        if self.status == 'Retired':
            return

        damaged = self.assetdamage_set.filter(
            status__in=['Reported', 'Under Repair']
        ).exists()

        if damaged:
            self.status = 'Damaged'

        else:
            under_service = self.assetservice_set.filter(
                service_status__in=['Pending', 'In Progress']
            ).exists()

            if under_service:
                self.status = 'Under Service'

            else:
                assigned = self.assetassignment_set.filter(
                    return_date__isnull=True
                ).exists()

                if assigned:
                    self.status = 'Assigned'

                else:
                    self.status = 'Available'

        self.save(update_fields=['status'])


# ==============================
# ASSET ASSIGNMENT
# ==============================

class AssetAssignment(models.Model):

    asset = models.ForeignKey(
        Asset,
        on_delete=models.PROTECT
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT
    )

    assigned_date = models.DateField()

    return_date = models.DateField(
        blank=True,
        null=True
    )

    remarks = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.employee.name + " - " + self.asset.asset_code

    def save(self, *args, **kwargs):

        self.full_clean()

        old_asset_id = None

        if self.pk:
            old_asset_id = AssetAssignment.objects.get(
                pk=self.pk
            ).asset_id

        super().save(*args, **kwargs)

        if old_asset_id and old_asset_id != self.asset_id:
            old_asset = Asset.objects.get(id=old_asset_id)
            old_asset.update_status()

        self.asset.update_status()

    def clean(self):

        if self.asset.asset_type != 'Personal':
            raise ValidationError(
                "Infrastructure Asset cannot be assigned to an Employee."
            )

        if not self.return_date:

            if self.asset.status == 'Retired':
                raise ValidationError(
                    "Retired Asset cannot be assigned."
                )

            damaged = self.asset.assetdamage_set.filter(
                status__in=['Reported', 'Under Repair']
            ).exists()

            if damaged:
                raise ValidationError(
                    "Damaged Asset cannot be assigned."
                )

            under_service = self.asset.assetservice_set.filter(
                service_status__in=['Pending', 'In Progress']
            ).exists()

            if under_service:
                raise ValidationError(
                    "Asset under Service cannot be assigned."
                )

            existing_assignment = AssetAssignment.objects.filter(
                asset=self.asset,
                return_date__isnull=True
            ).exclude(pk=self.pk).exists()

            if existing_assignment:
                raise ValidationError(
                    "This Asset is already assigned to another Employee."
                )


# ==============================
# ASSET SERVICE
# ==============================

class AssetService(models.Model):

    asset = models.ForeignKey(
        Asset,
        on_delete=models.PROTECT
    )

    vendor = models.CharField(max_length=150)

    service_date = models.DateField()

    SERVICE_STATUS = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    service_status = models.CharField(
        max_length=20,
        choices=SERVICE_STATUS,
        default='Pending'
    )

    warranty = models.CharField(
        max_length=100,
        blank=True
    )

    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.asset.asset_code + " - " + self.vendor

    def save(self, *args, **kwargs):

        old_asset_id = None

        if self.pk:
            old_asset_id = AssetService.objects.get(
                pk=self.pk
            ).asset_id

        super().save(*args, **kwargs)

        if old_asset_id and old_asset_id != self.asset_id:
            old_asset = Asset.objects.get(id=old_asset_id)
            old_asset.update_status()

        self.asset.update_status()


# ==============================
# ASSET DAMAGE
# ==============================

class AssetDamage(models.Model):

    DAMAGE_STATUS = [
        ('Reported', 'Reported'),
        ('Under Repair', 'Under Repair'),
        ('Resolved', 'Resolved'),
    ]

    asset = models.ForeignKey(
        Asset,
        on_delete=models.PROTECT
    )

    reported_date = models.DateField()

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=DAMAGE_STATUS,
        default='Reported'
    )

    def __str__(self):
        return self.asset.asset_code + " - " + self.status

    def save(self, *args, **kwargs):

        old_asset_id = None

        if self.pk:
            old_asset_id = AssetDamage.objects.get(
                pk=self.pk
            ).asset_id

        super().save(*args, **kwargs)

        if old_asset_id and old_asset_id != self.asset_id:
            old_asset = Asset.objects.get(id=old_asset_id)
            old_asset.update_status()

        self.asset.update_status()
