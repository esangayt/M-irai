from django.core.management.base import BaseCommand
from django.utils.text import slugify
from packages.product.models import Producto, Categoria


class Command(BaseCommand):
    help = 'Genera slugs únicos para productos y categorías que no los tienen'

    def handle(self, *args, **options):
        self.stdout.write('Generando slugs para categorías...')

        # Generar slugs para categorías
        categorias_sin_slug = Categoria.objects.filter(slug='')
        for categoria in categorias_sin_slug:
            base_slug = slugify(categoria.nombre)
            slug = base_slug
            counter = 1
            while Categoria.objects.filter(slug=slug).exclude(pk=categoria.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            categoria.slug = slug
            categoria.save()
            self.stdout.write(f'  ✓ Categoría "{categoria.nombre}" -> slug: "{slug}"')

        self.stdout.write(self.style.SUCCESS(f'Procesadas {categorias_sin_slug.count()} categorías'))

        # Generar slugs para productos
        self.stdout.write('\nGenerando slugs para productos...')
        productos_sin_slug = Producto.objects.filter(slug='')

        for producto in productos_sin_slug:
            base_slug = slugify(producto.nombre)
            slug = base_slug
            counter = 1
            while Producto.objects.filter(slug=slug).exclude(pk=producto.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            producto.slug = slug
            producto.save()
            self.stdout.write(f'  ✓ Producto "{producto.nombre}" -> slug: "{slug}"')

        self.stdout.write(self.style.SUCCESS(f'\nProcesados {productos_sin_slug.count()} productos'))
        self.stdout.write(self.style.SUCCESS('¡Proceso completado exitosamente!'))
# Este archivo es necesario para que Python reconozca el directorio como un paquete

