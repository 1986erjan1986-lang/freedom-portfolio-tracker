from decimal import Decimal
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from .models import Asset, Transaction
from .forms import AssetForm, TransactionForm
from .services import update_all_prices, get_usd_kzt_rate

class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'portfolio/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        transactions = Transaction.objects.filter(user=self.request.user).select_related('asset')

        portfolio = {}
        for tx in transactions:
            ticker = tx.asset.ticker
            if ticker not in portfolio:
                portfolio[ticker] = {
                    'asset': tx.asset,
                    'qty': Decimal('0'),
                    'invested': Decimal('0'),
                }
            if tx.transaction_type == 'BUY':
                portfolio[ticker]['qty'] += tx.quantity
                portfolio[ticker]['invested'] += (tx.quantity * tx.price) + tx.commission
            elif tx.transaction_type == 'SELL':
                if portfolio[ticker]['qty'] > 0:
                    avg_cost = portfolio[ticker]['invested'] / portfolio[ticker]['qty']
                    portfolio[ticker]['invested'] -= avg_cost * tx.quantity
                portfolio[ticker]['qty'] -= tx.quantity

        positions = []
        total_usd = Decimal('0')
        total_kzt = Decimal('0')
        invested_usd = Decimal('0')
        invested_kzt = Decimal('0')

        for ticker, data in portfolio.items():
            if data['qty'] > 0:
                avg_price = data['invested'] / data['qty']
                current_val = data['qty'] * data['asset'].current_price
                pnl = current_val - data['invested']
                pnl_pct = (pnl / data['invested'] * 100) if data['invested'] > 0 else Decimal('0')

                if data['asset'].currency == 'USD':
                    total_usd += current_val
                    invested_usd += data['invested']
                else:
                    total_kzt += current_val
                    invested_kzt += data['invested']

                positions.append({
                    'asset': data['asset'],
                    'qty': round(data['qty'], 4).normalize(),
                    'avg_price': round(avg_price, 4),
                    'invested': round(data['invested'], 2),
                    'current_val': round(current_val, 2),
                    'pnl': round(pnl, 2),
                    'pnl_pct': round(pnl_pct, 2),
                })

        usd_rate = get_usd_kzt_rate()
        context.update({
            'positions': positions,
            'total_usd': round(total_usd, 2),
            'invested_usd': round(invested_usd, 2),
            'pnl_usd': round(total_usd - invested_usd, 2),
            'total_kzt': round(total_kzt, 2),
            'invested_kzt': round(invested_kzt, 2),
            'pnl_kzt': round(total_kzt - invested_kzt, 2),
            'grand_total_kzt': round(total_kzt + (total_usd * usd_rate), 2),
            'usd_rate': round(usd_rate, 2),
        })
        return context

@login_required
def refresh_prices_view(request):
    count = update_all_prices()
    messages.success(request, f"Котировки успешно обновлены ({count} бумаг).")
    return redirect('dashboard')

class TransactionListView(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = 'portfolio/transaction_list.html'
    context_object_name = 'transactions'

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).select_related('asset')

class TransactionCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'portfolio/form.html'
    success_url = reverse_lazy('dashboard')
    extra_context = {'title': 'Добавить сделку'}

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class TransactionUpdateView(LoginRequiredMixin, UpdateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'portfolio/form.html'
    success_url = reverse_lazy('transaction_list')
    extra_context = {'title': 'Редактировать сделку'}

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

class TransactionDeleteView(LoginRequiredMixin, DeleteView):
    model = Transaction
    template_name = 'portfolio/confirm_delete.html'
    success_url = reverse_lazy('transaction_list')

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

class AssetCreateView(LoginRequiredMixin, CreateView):
    model = Asset
    form_class = AssetForm
    template_name = 'portfolio/form.html'
    success_url = reverse_lazy('transaction_create')
    extra_context = {'title': 'Добавить новую бумагу (тикер)'}