from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Asset(models.Model):
    CURRENCY_CHOICES = [
        ('USD', 'Доллар США ($)'),
        ('KZT', 'Казахстанский тенге (₸)'),
    ]
    EXCHANGE_CHOICES = [
        ('US', 'Биржи США (NASDAQ/NYSE)'),
        ('KASE', 'Казахстанская фондовая биржа (KASE)'),
    ]

    ticker = models.CharField("Тикер (например, GRAB.US или KZTO.KZ)", max_length=20, unique=True)
    name = models.CharField("Название компании", max_length=100)
    exchange = models.CharField("Биржа", max_length=10, choices=EXCHANGE_CHOICES, default='US')
    currency = models.CharField("Валюта", max_length=3, choices=CURRENCY_CHOICES, default='USD')
    current_price = models.DecimalField("Текущая цена", max_digits=12, decimal_places=4, default=0)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Актив"
        verbose_name_plural = "Активы"
        ordering = ['ticker']

    def __str__(self):
        return f"{self.ticker} — {self.name} ({self.currency})"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('BUY', 'Покупка'),
        ('SELL', 'Продажа'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions', verbose_name="Пользователь")
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, verbose_name="Актив")
    transaction_type = models.CharField("Тип операции", max_length=4, choices=TYPE_CHOICES, default='BUY')
    quantity = models.DecimalField("Количество", max_digits=12, decimal_places=4)
    price = models.DecimalField("Цена за 1 шт.", max_digits=12, decimal_places=4)
    commission = models.DecimalField("Комиссия брокера", max_digits=10, decimal_places=4, default=0)
    date = models.DateTimeField("Дата сделки", default=timezone.now)

    class Meta:
        verbose_name = "Сделка"
        verbose_name_plural = "Сделки"
        ordering = ['-date']

    def __str__(self):
        return f"{self.get_transaction_type_display()} {self.asset.ticker} ({self.quantity} шт.)"

    @property
    def total_amount(self):
        if self.transaction_type == 'BUY':
            return (self.quantity * self.price) + self.commission
        return (self.quantity * self.price) - self.commission