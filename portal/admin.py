from django.contrib import admin

from .models import Category, Product, Service, Technician

admin.site.site_header = "Alau Term · Управление"
admin.site.site_title = "Alau Term CRM"
admin.site.index_title = "Каталог, услуги и сотрудники"
admin.site.site_url = "/crm/"


@admin.register(Category, Service)
class CatalogueAdmin(admin.ModelAdmin):
    list_display = ("name_ru", "name_kk", "active", "rank")
    list_filter = ("active",)
    search_fields = ("name_ru", "name_kk", "slug")


@admin.register(Product)
class ProductAdmin(CatalogueAdmin):
    list_display = ("name_ru", "sku", "category", "active", "rank")
    list_filter = ("active", "category")
    search_fields = (*CatalogueAdmin.search_fields, "sku")
    list_select_related = ("category",)


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ("name", "specialty", "active")
    list_filter = ("active",)
    search_fields = ("name", "specialty")
