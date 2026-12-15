from django.db import models
from django.contrib.auth.models import User


# 1. Поставщики
class Supplier(models.Model):
    TYPE_CHOICES = [
        ('profile', 'Поставщик профиля'),
        ('glass', 'Поставщик стеклопакетов'),
        ('hardware', 'Поставщик фурнитуры'),
        ('sealant', 'Поставщик уплотнителей'),
        ('other', 'Другое'),
    ]
    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование', max_length=200)
    inn = models.CharField('ИНН', max_length=12)

    class Meta:
        verbose_name = 'Поставщик'
        verbose_name_plural = 'Поставщики'

    def __str__(self):
        return self.name


# 2. Материалы (сырьё для производства окон и дверей)
class Material(models.Model):
    TYPE_CHOICES = [
        ('pvc_profile', 'ПВХ-профиль'),
        ('alu_profile', 'Алюминиевый профиль'),
        ('glass_unit', 'Стеклопакет'),
        ('hardware', 'Фурнитура'),
        ('sealant', 'Уплотнитель'),
        ('reinforcement', 'Армирование'),
        ('screw', 'Крепёж'),
    ]
    name = models.CharField('Наименование', max_length=200)
    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, verbose_name='Поставщик')
    package_quantity = models.IntegerField('Количество в упаковке', default=1)
    unit = models.CharField('Единица измерения', max_length=20, default='шт.')
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Изображение', upload_to='materials/', blank=True)
    cost = models.DecimalField('Стоимость', max_digits=10, decimal_places=2)
    stock_quantity = models.IntegerField('Количество на складе')
    min_quantity = models.IntegerField('Минимальное допустимое количество')

    class Meta:
        verbose_name = 'Материал'
        verbose_name_plural = 'Материалы'

    def __str__(self):
        return self.name


# 3. Продукция (окна и двери)
class Product(models.Model):
    TYPE_CHOICES = [
        ('pvc_window', 'Окно ПВХ'),
        ('alu_window', 'Алюминиевое окно'),
        ('entrance_door', 'Входная дверь'),
        ('interior_door', 'Межкомнатная дверь'),
        ('balcony_block', 'Балконный блок'),
    ]
    article = models.CharField('Артикул', max_length=50, unique=True)
    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование', max_length=200)
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Изображение', upload_to='products/', blank=True)
    min_price = models.DecimalField('Мин. стоимость для партнёра', max_digits=10, decimal_places=2)
    width = models.DecimalField('Ширина изделия, мм', max_digits=8, decimal_places=2, default=0)
    height = models.DecimalField('Высота изделия, мм', max_digits=8, decimal_places=2, default=0)
    profile_type = models.CharField('Тип профиля', max_length=50, default='Rehau Blitz')
    glass_unit = models.CharField('Тип стеклопакета', max_length=50, default='2-камерный')
    color = models.CharField('Цвет ламинации', max_length=50, default='Белый')
    hardware_brand = models.CharField('Марка фурнитуры', max_length=50, default='Roto')
    manufacturing_time = models.IntegerField('Время изготовления (дней)')
    cost_price = models.DecimalField('Себестоимость', max_digits=10, decimal_places=2, default=0)
    workshop_number = models.CharField('Номер цеха', max_length=10, default='1')
    workers_count = models.IntegerField('Количество человек на производстве', default=0)
    materials = models.ManyToManyField(Material, verbose_name='Необходимые материалы', blank=True)

    class Meta:
        verbose_name = 'Продукция'
        verbose_name_plural = 'Продукция'

    def __str__(self):
        return f"{self.article} - {self.name}"


# 4. Партнёры
class Partner(models.Model):
    TYPE_CHOICES = [
        ('dealer', 'Дилер'),
        ('install_team', 'Монтажная организация'),
        ('construction', 'Строительная компания'),
        ('retail', 'Розничный салон'),
    ]
    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование компании', max_length=200)
    legal_address = models.CharField('Юридический адрес', max_length=300, blank=True)
    inn = models.CharField('ИНН', max_length=12)
    director = models.CharField('ФИО директора', max_length=200)
    email = models.EmailField('Email')
    phone = models.CharField('Телефон', max_length=20)
    logo = models.ImageField('Логотип', upload_to='partners/logos/', blank=True)
    rating = models.IntegerField('Рейтинг', default=0)
    sales_places = models.TextField('Каналы продаж', blank=True)
    total_sales_volume = models.DecimalField('Общий объём продаж', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Партнёр'
        verbose_name_plural = 'Партнёры'

    def __str__(self):
        return self.name


# 5. Заявки
class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('awaiting_payment', 'Ожидает предоплаты'),
        ('in_production', 'В производстве'),
        ('ready', 'Готова к отгрузке'),
        ('fulfilled', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, verbose_name='Партнёр')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='Менеджер')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    total_amount = models.DecimalField('Сумма', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    payment_deadline = models.DateTimeField('Дедлайн оплаты', blank=True, null=True)
    is_prepaid = models.BooleanField('Предоплата внесена', default=False)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заявка #{self.id} от {self.partner.name}"


# 6. Позиции заявки
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Заявка', related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Продукция')
    quantity = models.IntegerField('Количество')
    unit_price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2)
    production_date = models.DateField('Дата производства', blank=True, null=True)

    class Meta:
        verbose_name = 'Позиция заявки'
        verbose_name_plural = 'Позиции заявки'

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    @property
    def total(self):
        return self.quantity * self.unit_price


# 7. Журнал входов в админку (отдельная таблица без связей)
class LoginLog(models.Model):
    username = models.CharField('Имя пользователя', max_length=150)
    login_time = models.DateTimeField('Время входа', auto_now_add=True)
    ip_address = models.GenericIPAddressField('IP-адрес', null=True, blank=True)
    user_agent = models.TextField('User Agent', blank=True)
    success = models.BooleanField('Успешный вход', default=True)

    class Meta:
        verbose_name = 'Запись входа'
        verbose_name_plural = 'Журнал входов'
        ordering = ['-login_time']

    def __str__(self):
        status = 'успешно' if self.success else 'неудачно'
        return f"{self.username} — {self.login_time:%d.%m.%Y %H:%M} ({status})"