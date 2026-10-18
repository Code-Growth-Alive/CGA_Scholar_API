from django.db import models
from django.contrib.auth.models import AbstractUser

class Plan(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class User(AbstractUser):
    ROLE = (
        ('promoter', 'Promoter'),
        ('director', 'Director'),
        ('supervisor', 'Supervisor'),
        ('cashier', 'Cashier'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=20, choices=ROLE)

    def __str__(self):
        return self.username + " (" + self.get_role_display() + ")"

class School(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='school_logos/', null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    owner = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='schools')


    def __str__(self):
        return self.name

    def get_owner_name(self):
        return self.owner.username if self.owner else "No owner assigned"

    def add_owner(self, owner):
        if owner and owner.role == 'admin':
            self.owner = owner
            self.save()
        else:
            raise ValueError("Invalid owner. Must be a user with role 'admin'.")
    def remove_owner(self):
        self.owner = None
        self.save()


class Subscription(models.Model):
    school = models.ForeignKey('School', on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey('Plan', on_delete=models.CASCADE, related_name='subscriptions')
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.school.name} - {self.plan.name}"

class Feature(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    plans = models.ManyToManyField('Plan', related_name='features')

    def __str__(self):
        return self.name

class Direction(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    director = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='directions')
    school = models.ForeignKey('School', on_delete=models.CASCADE, related_name='directions')

    def __str__(self):
        return self.name

    def get_director_name(self):
        return self.director.username if self.director else "No director assigned"

    def add_director(self, director):
        if director and director.role == 'director':
            self.director = director
            self.save()
        else:
            raise ValueError("Invalid director. Must be a user with role 'director'.")

class Cash_Box(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    cashier = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='cashiers')
    direction = models.ForeignKey('Direction', on_delete=models.CASCADE, related_name='cashiers')

    def __str__(self):
        return self.name

    def get_cashier_name(self):
        return self.cashier.username if self.cashier else "No cashier assigned"

    def get_direction_name(self):
        return self.direction.name if self.direction else "No direction assigned"

    def add_cashier(self, cashier):
        if cashier and cashier.role == 'cashier':
            self.cashier = cashier
            self.save()
        else:
            raise ValueError("Invalid cashier. Must be a user with role 'cashier'.")

    def remove_cashier(self):
        self.cashier = None
        self.save()

    def delete(self, using = ..., keep_parents = ...):
        return super().delete(using, keep_parents)