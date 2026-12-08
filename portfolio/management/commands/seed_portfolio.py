from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from portfolio.models import Asset, Transaction
from portfolio.services import update_all_prices


class Command(BaseCommand):
    help = "Заполняет базу стартовыми активами и сделками из Freedom Broker"

    def handle(self, *args, **kwargs):
        user = User.objects.first()
        if not user:
            self.stdout.write(self.style.ERROR("Сначала создайте суперпользователя (createsuperuser)!"))
            return

        initial_data = [
            ("GRAB.US", "Grab Holdings", "US", "USD", 1, "3.30"),
            ("INUV.US", "Inuvo Inc.", "US", "USD", 5, "1.4419"),
            ("GEMI.US", "Gemini Therapeutics", "US", "USD", 1, "5.13"),
            ("SKYX.US", "SKYX Platforms", "US", "USD", 5, "1.04"),
            ("GAIA.US", "Gaia Inc.", "US", "USD", 2, "2.36"),
            ("KZTO.KZ", "КазТрансОйл", "KASE", "KZT", 3, "1175.00"),
            ("KEGC.KZ", "KEGOC", "KASE", "KZT", 3, "1453.50"),
        ]

        for ticker, name, exchange, currency, qty, buy_price in initial_data:
            asset, created = Asset.objects.get_or_create(
                ticker=ticker,
                defaults={"name": name, "exchange": exchange, "currency": currency}
            )
            if not Transaction.objects.filter(user=user, asset=asset).exists():
                Transaction.objects.create(
                    user=user,
                    asset=asset,
                    transaction_type="BUY",
                    quantity=qty,
                    price=buy_price,
                    commission=0
                )

        self.stdout.write("Активы и сделки загружены. Обновляем рыночные котировки...")
        count = update_all_prices()
        self.stdout.write(self.style.SUCCESS(f"Готово! Обновлено котировок: {count}"))