from django.contrib import admin
from .models import Asset, Transaction


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('ticker', 'name', 'exchange', 'currency', 'current_price', 'updated_at')
    list_filter = ('exchange', 'currency')
    search_fields = ('ticker', 'name')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'user', 'transaction_type', 'asset', 'quantity', 'price', 'commission')
    list_filter = ('transaction_type', 'asset__exchange', 'user')
    search_fields = ('asset__ticker', 'asset__name')