from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import Sum, Q
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404

from accounts.models import Account
from colorfield.fields import ColorField


class Grid(models.Model):
    code = models.CharField(max_length=5, unique=True)
    name = models.CharField(max_length = 10)
    colour = ColorField(default=None, null=True, format='rgb')
    columns = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    rows = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    available = models.BooleanField(default=False)
    booklet_static_path = models.CharField(max_length=200, null=True, blank=True, default=None)

    def get_absolute_url(self):
        return reverse_lazy('challenges:grid', kwargs={'code': self.code})

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Grid'

class Challenge(models.Model):
    code = models.CharField(max_length = 10, unique=True, null=True, blank=True)
    name = models.CharField(max_length = 100, null=True, blank=True)
    authors = models.ManyToManyField(Account, related_name='challenges_authored', blank=True)
    judges = models.ManyToManyField(Account, related_name='challenges_judged', blank=True)
    booklet_page = models.PositiveIntegerField(null=True, blank=True)
    points = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)])
    bonus_points = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)])

    # need to add scoring criteria somehow

    grid = models.ForeignKey(Grid, on_delete=models.PROTECT, related_name='challenges', null=True, blank=True)
    row = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)], null=True, blank=True)
    column = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)], null=True, blank=True)

    def get_code(self):
        column_letter = chr(ord('A') + self.column - 1)

        return f'{self.grid.code}-{column_letter}{self.row}'

    def update_points(self):
        totals = self.criteria.aggregate(
            points=Sum('max_points', filter=Q(is_bonus=False)),
            bonus_points=Sum('max_points', filter=Q(is_bonus=True)))
        
        self.points, self.bonus_points = (totals['points'], totals['bonus_points'])
        super().save(update_fields=['points', 'bonus_points'])
    
    def clean(self):
        super().clean()

        if self.row is None and self.column is None:
            return

        errors = []
        if self.row is None or self.column is None:
            errors.append('Incomplete position')
        if self.grid is None:
            errors.append('Cannot set position without setting grid')

        # returns errors here, so it wont try comparison with none value below. e.g. None < 5 raises TypeError
        if errors:
            raise ValidationError(errors)
        
        if self.row > self.grid.rows:
            errors.append("Row out of grid's dimensions")
        if self.column > self.grid.columns:
            errors.append("Column out of grid's dimensions")

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.grid is not None and self.row is not None and self.column is not None:
            self.code = self.get_code()

        if self.row is None or self.column is None:
            self.code = None
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse_lazy('challenges:challenge', kwargs={'code': self.code})

    def __str__(self):
        return f'{self.code} {self.name}'

    class Meta:
        verbose_name = 'Challenge'
        ordering = ("code",)
        constraints = [models.UniqueConstraint(fields=('grid', 'row', 'column'), name='unique_bingo_grid_placement')]

class ScoringCriterion(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.PROTECT, related_name='criteria')
    description = models.TextField(max_length=1000, null=True, blank=True)
    max_points = models.FloatField(default=0, validators=[MinValueValidator(0)])
    is_bonus = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        old_challenge = None
        if self.pk: # checks if exists already. otherwise new criterion saving will throw exception
            old_challenge = ScoringCriterion.objects.get(pk=self.pk).challenge  # Get explicitly from db to avoid race confusion
        super().save(*args, **kwargs)

        if old_challenge is not None and old_challenge != self.challenge: # to avoid doing it twice to the same challenge
            old_challenge.update_points()
        self.challenge.update_points()

    def delete(self, using=None, keep_parents=False):
        old_challenge = ScoringCriterion.objects.get(pk=self.pk).challenge  # Get explicitly from db to avoid race confusion
        result = super().delete(using, keep_parents)
        if old_challenge:
            old_challenge.update_points()
        return result
        
    class Meta:
        verbose_name = 'Scoring Criterion'
        verbose_name_plural = 'Scoring Criteria'