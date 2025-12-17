# lab8/app/models.py
from django.db import models

# Внимание: модели User здесь нет, она нужна только для связей. 
# Мы предполагаем, что поля CreatorID и ModeratorID являются просто числами.

class Component(models.Model):
    """
    Соответствует Go-структуре Component.
    """
    id = models.IntegerField(primary_key=True)
    image = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255)
    power = models.IntegerField()
    # float32 в Go лучше всего соответствует DecimalField в Django для точности
    coeff = models.DecimalField(max_digits=5, decimal_places=2) 
    is_delete = models.BooleanField(default=False)

    class Meta:
        db_table = 'component'
        
    def __str__(self):
        return self.title


class BidUPS(models.Model):
    """
    Соответствует Go-структуре BidUPS. Заявка.
    """
    status = models.CharField(max_length=50, default='новый')
    date_update = models.DateTimeField(auto_now=True)
    date_finish = models.DateTimeField(null=True, blank=True)
    creator_id = models.PositiveIntegerField() # uint в Go
    moderator_id = models.PositiveIntegerField(null=True, blank=True)

    incoming_current = models.IntegerField(default=0)
    
    # CalculatedPowerCount не нужен в модели, это просто счетчик.

    class Meta:
        db_table = 'bid_ups'

    def __str__(self):
        return f"Bid {self.id} - Status: {self.status}"


class CalcUPS(models.Model):
    """
    Соответствует Go-структуре CalcUPS. Связь Заявка-Компонент и результат расчета.
    """
    # ID - primaryKey, autoIncrement по умолчанию в Django

    bid = models.ForeignKey(BidUPS, related_name='components_links', on_delete=models.CASCADE)
    component = models.ForeignKey(Component, related_name='calc_links', on_delete=models.CASCADE)
    
    count = models.IntegerField(null=True, blank=True)
    
    # Результаты расчета
    calculated_power = models.IntegerField(null=True, blank=True)
    battery_life = models.IntegerField(default=0)

    class Meta:
        db_table = 'calc_ups'
        # Уникальность связки BidID и ComponentID
        unique_together = (('bid', 'component'),) 
        
    def __str__(self):
        return f"Calc {self.id} for Bid {self.bid.id}"