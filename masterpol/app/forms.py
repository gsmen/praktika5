import re
from django import forms
from .models import Partner, Order, OrderItem, Product, Material


class PartnerForm(forms.ModelForm):
    """Форма для добавления партнёра с валидацией"""
    class Meta:
        model = Partner
        fields = [
            'type', 'name', 'legal_address', 'inn',
            'director', 'email', 'phone', 'sales_places', 'rating'
        ]
        widgets = {
            'type': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ООО "Окна-Сити"'}),
            'legal_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'г. Абакан, ул. Пушкина, 10'}),
            'inn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234567890'}),
            'director': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов И.И.'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'info@okna.ru'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (3902) 12-34-56'}),
            'sales_places': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

    def clean_email(self):
        """Проверка email: наличие @ и домена"""
        email = self.cleaned_data.get('email', '')
        if '@' not in email or '.' not in email.split('@')[-1]:
            raise forms.ValidationError(
                'Некорректный формат email. Пример: info@okna.ru'
            )
        return email

    def clean_phone(self):
        """Проверка телефона: только цифры, +, -, (, ), пробелы"""
        phone = self.cleaned_data.get('phone', '')
        if not re.match(r'^[\d\+\-\(\)\s]+$', phone):
            raise forms.ValidationError(
                'Телефон должен содержать только цифры, +, -, (, ) и пробелы'
            )
        return phone

    def clean_rating(self):
        """Запрет отрицательного рейтинга с обработкой исключений"""
        rating = self.cleaned_data.get('rating', 0)
        try:
            rating_value = int(rating)
            if rating_value < 0:
                raise ValueError("Рейтинг не может быть отрицательным")
        except (ValueError, TypeError) as e:
            raise forms.ValidationError(
                f'Рейтинг должен быть целым неотрицательным числом. {e}'
            )
        return rating_value


class OrderForm(forms.ModelForm):
    """Форма для создания заявки"""
    class Meta:
        model = Order
        fields = ['partner', 'status']
        widgets = {
            'partner': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class OrderItemForm(forms.ModelForm):
    """Форма для позиции заявки"""
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }


class MaterialCalculationForm(forms.Form):
    """Форма для расчёта потребности в материале"""
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        label='Продукция (окно/дверь)',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    material = forms.ModelChoiceField(
        queryset=Material.objects.all(),
        label='Материал (профиль/стеклопакет/фурнитура)',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quantity = forms.IntegerField(
        label='Количество изделий',
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1})
    )
    waste_percent = forms.FloatField(
        label='Процент брака и отходов (%)',
        initial=5,
        min_value=0,
        max_value=100,
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100})
    )