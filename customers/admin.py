from django.contrib import admin
from django.utils.html import format_html
from django_tenants.admin import TenantAdminMixin
from django_tenants.utils import get_public_schema_name
from unfold.admin import ModelAdmin
from unfold.decorators import display

from customers.models import Client, Domain


@admin.register(Client)
class ClientAdmin(TenantAdminMixin, ModelAdmin):
    list_display = (
        'name',
        'display_schema',
        'display_status',
        'paid_until',
        'on_trial',
        'created_on'
    )
    list_filter = ('on_trial', 'paid_until', 'created_on')
    search_fields = ('name', 'schema_name')
    readonly_fields = ('schema_name', 'created_on', 'display_domains')

    fieldsets = (
        ('Información del Cliente', {
            'fields': ('name', 'schema_name'),
            'classes': ['tab'],
        }),
        ('Estado de Suscripción', {
            'fields': ('paid_until', 'on_trial'),
            'classes': ['tab'],
        }),
        ('Dominios Asociados', {
            'fields': ('display_domains',),
            'classes': ['tab'],
        }),
        ('Información del Sistema', {
            'fields': ('created_on',),
            'classes': ['tab'],
        }),
    )

    @display(description="Schema", ordering="schema_name")
    def display_schema(self, obj):
        if obj.schema_name == get_public_schema_name():
            return format_html(
                '<span style="background: #8b5cf6; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 600;">🌐 Public</span>'
            )
        return format_html(
            '<code style="background: #f3f4f6; padding: 4px 8px; border-radius: 4px; font-size: 12px;">{}</code>',
            obj.schema_name
        )

    @display(description="Estado")
    def display_status(self, obj):
        from datetime import date

        if obj.on_trial:
            return format_html(
                '<span style="background: #fbbf24; color: #78350f; padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 600;">🔄 Trial</span>'
            )

        if obj.paid_until < date.today():
            return format_html(
                '<span style="background: #ef4444; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 600;">❌ Expirado</span>'
            )

        return format_html(
            '<span style="background: #10b981; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 600;">✅ Activo</span>'
        )

    @display(description="Dominios Registrados")
    def display_domains(self, obj):
        domains = Domain.objects.filter(tenant=obj)
        if not domains.exists():
            return format_html('<p style="color: #6b7280;">No hay dominios registrados</p>')

        domain_list = '<ul style="margin: 0; padding-left: 20px;">'
        for domain in domains:
            primary_badge = '<span style="background: #10b981; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">PRIMARY</span>' if domain.is_primary else ''
            domain_list += f'<li style="margin: 4px 0;"><strong>{domain.domain}</strong>{primary_badge}</li>'
        domain_list += '</ul>'

        return format_html(domain_list)

    def has_module_permission(self, request):
        return request.tenant.schema_name == get_public_schema_name()


@admin.register(Domain)
class DomainAdmin(ModelAdmin):
    list_display = ('domain', 'tenant', 'display_primary')
    list_filter = ('is_primary',)
    search_fields = ('domain', 'tenant__name')

    @display(description="Principal", ordering="is_primary")
    def display_primary(self, obj):
        if obj.is_primary:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">✓ Sí</span>'
            )
        return format_html(
            '<span style="background: #e5e7eb; color: #6b7280; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">No</span>'
        )
