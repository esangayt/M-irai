from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html

from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
from unfold.decorators import display

from packages.home.models import ConfiguracionSitio

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display = (
        'username',
        'email',
        'display_name',
        'display_status',
        'display_roles',
        'date_joined'
    )

    @display(description="Nombre Completo")
    def display_name(self, obj):
        if obj.first_name or obj.last_name:
            return f"{obj.first_name} {obj.last_name}".strip()
        return "-"

    @display(description="Estado")
    def display_status(self, obj):
        if obj.is_superuser:
            return format_html(
                '<span style="background: #ef4444; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">👑 Superusuario</span>'
            )
        elif obj.is_staff:
            return format_html(
                '<span style="background: #3b82f6; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">👨‍💼 Staff</span>'
            )
        elif obj.is_active:
            return format_html(
                '<span style="background: #10b981; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">✓ Activo</span>'
            )
        return format_html(
            '<span style="background: #6b7280; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">○ Inactivo</span>'
        )

    @display(description="Roles")
    def display_roles(self, obj):
        groups = obj.groups.all()
        if not groups:
            return "-"

        badges = []
        for group in groups[:3]:  # Mostrar máximo 3 grupos
            badges.append(f'<span style="background: #8b5cf6; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 10px;">{group.name}</span>')

        if groups.count() > 3:
            badges.append(f'<span style="color: #6b7280; font-size: 10px;">+{groups.count() - 3} más</span>')

        return format_html(' '.join(badges))


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    list_display = ('name', 'display_users_count', 'display_permissions_count')
    search_fields = ('name',)

    @display(description="Usuarios")
    def display_users_count(self, obj):
        count = obj.user_set.count()
        return format_html(
            '<span style="font-weight: 600; color: #3b82f6;">{}</span> <small style="color: #6b7280;">usuarios</small>',
            count
        )

    @display(description="Permisos")
    def display_permissions_count(self, obj):
        count = obj.permissions.count()
        return format_html(
            '<span style="font-weight: 600; color: #8b5cf6;">{}</span> <small style="color: #6b7280;">permisos</small>',
            count
        )


@admin.register(ConfiguracionSitio)
class ConfiguracionSitioAdmin(ModelAdmin):
    list_display = (
        'nombre_empresa',
        'display_contacto',
        'display_redes_sociales',
        'display_features',
    )

    readonly_fields = (
        'display_banner_preview',
        'display_social_links_preview',
        'display_whatsapp_preview',
    )

    fieldsets = (
        ('Banner Principal', {
            'fields': (
                'banner_titulo',
                'banner_subtitulo',
                'banner_imagen',
                'display_banner_preview',
                'banner_activo'
            ),
            'classes': ['tab'],
        }),
        ('Redes Sociales', {
            'fields': (
                'facebook_url',
                'instagram_url',
                'twitter_url',
                'linkedin_url',
                'youtube_url',
                'display_social_links_preview',
            ),
            'classes': ['tab'],
        }),
        ('WhatsApp', {
            'fields': (
                'whatsapp_numero',
                'whatsapp_mensaje_default',
                'whatsapp_activo',
                'display_whatsapp_preview',
            ),
            'classes': ['tab'],
        }),
        ('Información de Contacto', {
            'fields': (
                'nombre_empresa',
                'email_contacto',
                'telefono_contacto',
                'direccion'
            ),
            'classes': ['tab'],
        }),
        ('Footer y SEO', {
            'fields': (
                'anio',
                'meta_descripcion',
                'meta_keywords'
            ),
            'classes': ['tab'],
        }),
    )

    @display(description="Contacto")
    def display_contacto(self, obj):
        items = []
        if obj.email_contacto:
            items.append(f'📧 {obj.email_contacto}')
        if obj.telefono_contacto:
            items.append(f'📱 {obj.telefono_contacto}')
        return format_html('<br>'.join(items) if items else '-')

    @display(description="Redes Sociales")
    def display_redes_sociales(self, obj):
        redes = []
        if obj.facebook_url:
            redes.append('Facebook')
        if obj.instagram_url:
            redes.append('Instagram')
        if obj.twitter_url:
            redes.append('Twitter')
        if obj.linkedin_url:
            redes.append('LinkedIn')
        if obj.youtube_url:
            redes.append('YouTube')

        if not redes:
            return format_html('<span style="color: #6b7280;">Sin configurar</span>')

        return format_html(
            '<span style="background: #3b82f6; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{} redes</span>',
            len(redes)
        )

    @display(description="Características")
    def display_features(self, obj):
        features = []
        if obj.banner_activo:
            features.append('<span style="background: #10b981; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 10px;">🎨 Banner</span>')
        if obj.whatsapp_activo:
            features.append('<span style="background: #10b981; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 10px;">💬 WhatsApp</span>')

        return format_html(' '.join(features) if features else '-')

    @display(description="Vista Previa del Banner")
    def display_banner_preview(self, obj):
        if obj.banner_imagen:
            preview = f'<img src="{obj.banner_imagen.url}" style="max-width: 600px; max-height: 300px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 16px;" /><br>'
        else:
            preview = '<div style="width: 600px; height: 200px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 18px; margin-bottom: 16px;">Sin imagen de banner</div>'

        if obj.banner_titulo:
            preview += f'<div style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">{obj.banner_titulo}</div>'
        if obj.banner_subtitulo:
            preview += f'<div style="color: #6b7280; font-size: 16px;">{obj.banner_subtitulo}</div>'

        return format_html(preview)

    @display(description="Enlaces de Redes Sociales")
    def display_social_links_preview(self, obj):
        links = []

        if obj.facebook_url:
            links.append(f'<a href="{obj.facebook_url}" target="_blank" style="display: inline-block; background: #1877f2; color: white; padding: 8px 16px; border-radius: 8px; text-decoration: none; margin: 4px;">📘 Facebook</a>')
        if obj.instagram_url:
            links.append(f'<a href="{obj.instagram_url}" target="_blank" style="display: inline-block; background: #e4405f; color: white; padding: 8px 16px; border-radius: 8px; text-decoration: none; margin: 4px;">📷 Instagram</a>')
        if obj.twitter_url:
            links.append(f'<a href="{obj.twitter_url}" target="_blank" style="display: inline-block; background: #1da1f2; color: white; padding: 8px 16px; border-radius: 8px; text-decoration: none; margin: 4px;">🐦 Twitter</a>')
        if obj.linkedin_url:
            links.append(f'<a href="{obj.linkedin_url}" target="_blank" style="display: inline-block; background: #0a66c2; color: white; padding: 8px 16px; border-radius: 8px; text-decoration: none; margin: 4px;">💼 LinkedIn</a>')
        if obj.youtube_url:
            links.append(f'<a href="{obj.youtube_url}" target="_blank" style="display: inline-block; background: #ff0000; color: white; padding: 8px 16px; border-radius: 8px; text-decoration: none; margin: 4px;">▶️ YouTube</a>')

        if not links:
            return format_html('<p style="color: #6b7280;">No hay redes sociales configuradas</p>')

        return format_html('<div style="display: flex; flex-wrap: wrap; gap: 8px;">{}</div>', ''.join(links))

    @display(description="Configuración de WhatsApp")
    def display_whatsapp_preview(self, obj):
        if not obj.whatsapp_numero:
            return format_html('<p style="color: #6b7280;">WhatsApp no configurado</p>')

        wa_link = f"https://wa.me/{obj.whatsapp_numero.replace('+', '').replace(' ', '')}"
        if obj.whatsapp_mensaje_default:
            import urllib.parse
            wa_link += f"?text={urllib.parse.quote(obj.whatsapp_mensaje_default)}"

        status_badge = '<span style="background: #10b981; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600; margin-left: 8px;">✓ Activo</span>' if obj.whatsapp_activo else '<span style="background: #6b7280; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 11px; font-weight: 600;">○ Inactivo</span>'

        return format_html(
            '<div style="border: 2px solid #10b981; border-radius: 12px; padding: 20px; max-width: 500px;">'
            '<div style="font-size: 18px; font-weight: 700; margin-bottom: 12px; color: #10b981;">💬 WhatsApp {}</div>'
            '<div style="margin-bottom: 8px;"><strong>Número:</strong> {}</div>'
            '<div style="margin-bottom: 16px;"><strong>Mensaje:</strong> {}</div>'
            '<a href="{}" target="_blank" style="display: inline-block; background: #25d366; color: white; padding: 12px 24px; border-radius: 8px; text-decoration: none; font-weight: 600;">Probar enlace de WhatsApp</a>'
            '</div>',
            status_badge,
            obj.whatsapp_numero,
            obj.whatsapp_mensaje_default or '<em style="color: #6b7280;">Sin mensaje predefinido</em>',
            wa_link
        )

    def has_add_permission(self, request):
        return not ConfiguracionSitio.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
