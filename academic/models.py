from django.db import models
from saas.models import User, SchoolYear

class Staff(User):
    TYPE_CHOICES = [
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
        ('support', 'Support'),
        ('director', 'Director'),
        ('cashier', 'Cashier'),
    ]
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, null=True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    employee_id = models.CharField(max_length=20, unique=True)
    school = models.ForeignKey('School', on_delete=models.CASCADE, related_name='staff_members', null=True, blank=True)
    staff_type = models.CharField(max_length=10, choices=TYPE_CHOICES, null=True, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='staff_photos/', null=True, blank=True)

    def __str__(self):
        return self.username + " (" + self.get_staff_type_display() + ")"

    def get_full_name(self):
        return self.first_name + " " + self.last_name

class Student(User):
    matricule = models.CharField(max_length=20, unique=True)
    direction = models.ForeignKey('Direction', on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    birth_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to='student_photos/', null=True, blank=True)
    tuteur_name = models.CharField(max_length=100, null=True, blank=True)
    tuteur_phone_number = models.CharField(max_length=15, null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.username + " (" + self.matricule + ")"

    def get_full_name(self):
        return self.first_name + " " + self.last_name

class StudentClassHistory(models.Model):
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='class_history')
    direction = models.ForeignKey('Direction', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_history')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    class_id = models.ForeignKey('Class', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_history')
    school_year = models.ForeignKey('SchoolYear', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_history')

    def __str__(self):
        return f"{self.student.username} - {self.direction.name if self.direction else 'No direction'}"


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

class Class(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    direction = models.ForeignKey('Direction', on_delete=models.SET_NULL, null=True, blank=True, related_name='classes')

    def __str__(self):
        return self.name

    def get_direction_name(self):
        return self.direction.name if self.direction else "No direction assigned"

    def get_school_year_name(self):
        return self.school_year.name if self.school_year else "No school year assigned"

    def add_direction(self, direction):
        if direction and direction.role == 'director':
            self.direction = direction
            self.save()
        else:
            raise ValueError("Invalid direction. Must be a user with role 'director'.")

    def remove_direction(self):
        self.direction = None
        self.save()

class Assignment(models.Model):
    staff_id = models.ForeignKey('User', on_delete=models.CASCADE, related_name='assignments')
    class_id = models.ForeignKey('Class', on_delete=models.CASCADE, related_name='assignments')
    school_year = models.ForeignKey('SchoolYear', on_delete=models.SET_NULL, null=True, blank=True, related_name='assignments')
    subject = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.staff_id.username} - {self.class_id.name}"