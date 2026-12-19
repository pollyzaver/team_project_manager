"""Общие вспомогательные классы проекта: примесь DataMixin для CBV."""


class DataMixin:
    """Примесь с рутинными операциями классовых представлений.

    Выносит из представлений три повторяющиеся вещи:
    заголовок страницы (title_page), число записей на странице
    (paginate_by) и дополнительный контекст (extra_context).
    Примесь пишут первой в списке родителей, чтобы её атрибуты
    и методы имели приоритет над атрибутами базового класса Django.
    """

    # Заголовок страницы; попадает в шаблон как переменная title.
    title_page = None
    # Число записей на странице для классов-списков.
    paginate_by = 5
    # Дополнительные статические данные для шаблона.
    extra_context = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Копируем словарь для каждого экземпляра: иначе общий словарь
        # класса изменялся бы и «протекал» между представлениями.
        self.extra_context = dict(self.extra_context or {})
        if self.title_page:
            self.extra_context["title"] = self.title_page

    def get_mixin_context(self, context, **kwargs):
        """Добавить в контекст заголовок и переданные значения."""
        if self.title_page:
            context["title"] = self.title_page
        # Значения из kwargs (например, динамический title) главнее.
        context.update(kwargs)
        return context
