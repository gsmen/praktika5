from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import (
    ListView, DetailView, CreateView, TemplateView
)
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required  # ← ЭТО БЫЛО ПРОПУЩЕНО!
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse
from django.db.models import Sum, Q, F
from datetime import timedelta
import csv

from .models import Partner, Product, Material, Order, OrderItem, LoginLog
from .forms import PartnerForm, OrderForm, OrderItemForm, MaterialCalculationForm
from .permissions import is_admin


# ============================================================
# Миксин для ограничения доступа только администраторам
# ============================================================
class AdminRequiredMixin(UserPassesTestMixin):
    """Миксин: доступ только для администраторов."""

    def test_func(self):
        return is_admin(self.request.user)

    def handle_no_permission(self):
        messages.error(
            self.request,
            'У вас нет прав для выполнения этого действия. '
            'Обратитесь к администратору.'
        )
        return redirect(self.request.META.get('HTTP_REFERER', '/'))


# ============================================================
# Главная страница (дашборд)
# ============================================================
class HomeView(TemplateView):
    """Главная страница со статистикой и последними заявками."""
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['partners_count'] = Partner.objects.count()
        context['orders_count'] = Order.objects.count()
        context['active_orders'] = Order.objects.filter(
            status__in=['awaiting_payment', 'in_production']
        ).count()
        context['low_stock_materials'] = Material.objects.filter(
            stock_quantity__lt=F('min_quantity')
        ).count()
        context['recent_orders'] = Order.objects.select_related(
            'partner'
        ).order_by('-created_at')[:5]
        return context


# ============================================================
# Партнёры: список, детали, создание
# ============================================================
class PartnerListView(ListView):
    """Список партнёров с поиском, фильтрацией и пагинацией."""
    model = Partner
    template_name = 'partners.html'
    context_object_name = 'partners'
    paginate_by = 10  # по 10 партнёров на страницу

    def get_queryset(self):
        """Фильтрация по поиску и типу партнёра."""
        qs = super().get_queryset()

        search_query = self.request.GET.get('q', '').strip()
        partner_type = self.request.GET.get('type', '').strip()

        if search_query:
            qs = qs.filter(
                Q(name__icontains=search_query) |
                Q(director__icontains=search_query)
            )

        if partner_type:
            qs = qs.filter(type=partner_type)

        return qs

    def get_context_data(self, **kwargs):
        """Добавляем в контекст параметры поиска и статистику."""
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        context['current_type'] = self.request.GET.get('type', '')

        # Статистика по текущей выборке
        qs = self.get_queryset()
        context['stats'] = {
            'total': qs.count(),
            'total_orders': Order.objects.filter(partner__in=qs).count(),
            'total_revenue': Order.objects.filter(
                partner__in=qs, status='fulfilled'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
        }
        return context


class PartnerDetailView(DetailView):
    """Карточка партнёра с историей заявок."""
    model = Partner
    template_name = 'partner_detail.html'
    context_object_name = 'partner'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['partner_orders'] = Order.objects.filter(
            partner=self.object
        ).select_related('manager').order_by('-created_at')[:10]
        return context


class PartnerCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Создание нового партнёра (только для администратора)."""
    model = Partner
    form_class = PartnerForm
    template_name = 'add_partner.html'
    success_url = reverse_lazy('partners_list')

    def form_valid(self, form):
        """Сохраняем партнёра и выводим сообщение об успехе."""
        messages.success(
            self.request,
            f'Партнёр «{form.instance.name}» успешно добавлен!'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """При ошибке валидации выводим сообщение."""
        messages.error(
            self.request,
            'Ошибка при заполнении формы. Проверьте данные.'
        )
        return super().form_invalid(form)


# ============================================================
# Заявки: список, детали, создание
# ============================================================
class OrderListView(ListView):
    """Реестр заявок с фильтрацией по статусу."""
    model = Order
    template_name = 'orders.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        """Фильтрация по статусу заявки."""
        qs = super().get_queryset().select_related('partner')

        status_filter = self.request.GET.get('status', '').strip()
        if status_filter:
            qs = qs.filter(status=status_filter)

        return qs.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_status'] = self.request.GET.get('status', '')
        return context


class OrderDetailView(DetailView):
    """Детальная страница заявки с позициями."""
    model = Order
    template_name = 'order_detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        """Оптимизируем запросы через select_related."""
        return super().get_queryset().select_related('partner', 'manager')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        items = self.object.items.select_related('product').all()
        context['items'] = items
        context['items_total'] = sum(
            item.quantity * item.unit_price for item in items
        )
        return context


class OrderCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    """Создание новой заявки (только для администратора).

    Примечание: здесь используется упрощённая версия с одной формой.
    Для сложной логики с двумя формами (заявка + позиция)
    рекомендуется оставить FBV-версию.
    """
    model = Order
    form_class = OrderForm
    template_name = 'add_order.html'
    success_url = reverse_lazy('orders_list')

    def form_valid(self, form):
        """Сохраняем заявку с автозаполнением менеджера и дедлайна."""
        order = form.save(commit=False)
        order.manager = self.request.user
        order.payment_deadline = timezone.now() + timedelta(days=3)
        order.save()

        messages.success(
            self.request,
            f'Заявка #{order.id} успешно создана! '
            f'Дедлайн оплаты: {order.payment_deadline.strftime("%d.%m.%Y")}.'
        )
        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(self.request, 'Ошибка при заполнении формы.')
        return super().form_invalid(form)


# ============================================================
# FBV: расчёт материала (сложная форма с кастомной логикой)
# ============================================================
@login_required
def calculate_material(request):
    """Расчёт потребности в материале для производства окон/дверей."""
    result = None
    error = None

    if request.method == 'POST':
        form = MaterialCalculationForm(request.POST)
        if form.is_valid():
            try:
                product = form.cleaned_data['product']
                material = form.cleaned_data['material']
                quantity = form.cleaned_data['quantity']
                waste_percent = form.cleaned_data.get('waste_percent', 5)

                # Проверяем, используется ли материал в продукции
                if material not in product.materials.all():
                    error = (
                        f"Материал «{material.name}» не используется "
                        f"в продукции «{product.name}»"
                    )
                else:
                    # Нормы расхода материала на 1 изделие
                    consumption_per_unit = 1
                    if material.type == 'pvc_profile':
                        consumption_per_unit = 6  # 6 м профиля на 1 окно
                    elif material.type == 'sealant':
                        consumption_per_unit = 12  # 12 м уплотнителя
                    elif material.type == 'screw':
                        consumption_per_unit = 24  # 24 крепёжных элемента

                    base_amount = quantity * consumption_per_unit
                    total_with_waste = base_amount * (1 + waste_percent / 100)

                    result = {
                        'product': product.name,
                        'material': material.name,
                        'quantity': quantity,
                        'waste_percent': waste_percent,
                        'consumption_per_unit': consumption_per_unit,
                        'total_required': round(total_with_waste, 2),
                        'unit': material.unit,
                    }
            except Exception:
                error = (
                    "Ошибка расчёта: проверьте корректность "
                    "введённых ID и параметров"
                )
    else:
        form = MaterialCalculationForm()

    return render(request, 'calculate_material.html', {
        'form': form,
        'result': result,
        'error': error,
    })


# ============================================================
# FBV: экспорт партнёров в CSV (только для администратора)
# ============================================================
@login_required
def export_partners_csv(request):
    """Экспорт списка партнёров в CSV с учётом фильтров."""
    # Проверка роли
    if not is_admin(request.user):
        messages.error(request, 'Доступ запрещён.')
        return redirect('partners_list')

    partners = Partner.objects.all()

    # Применяем те же фильтры, что и в списке партнёров
    search_query = request.GET.get('q', '').strip()
    if search_query:
        partners = partners.filter(
            Q(name__icontains=search_query) |
            Q(director__icontains=search_query)
        )

    partner_type = request.GET.get('type', '').strip()
    if partner_type:
        partners = partners.filter(type=partner_type)

    # Создаём HTTP-ответ с типом text/csv
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = (
        'attachment; filename="partners_export.csv"'
    )

    # BOM для корректного отображения кириллицы в MS Excel
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Тип', 'Наименование', 'Юридический адрес', 'ИНН',
        'Директор', 'Телефон', 'Email', 'Рейтинг', 'Каналы продаж'
    ])

    for partner in partners:
        writer.writerow([
            partner.get_type_display(),
            partner.name,
            partner.legal_address,
            partner.inn,
            partner.director,
            partner.phone,
            partner.email,
            partner.rating,
            partner.sales_places
        ])

    return response


# ============================================================
# FBV: журнал входов в админку (только для администратора)
# ============================================================
@login_required
def login_logs(request):
    """Просмотр журнала входов в админку (только для администратора)."""
    if not is_admin(request.user):
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')

    logs = LoginLog.objects.all()[:100]  # Последние 100 записей
    return render(request, 'login_logs.html', {'logs': logs})