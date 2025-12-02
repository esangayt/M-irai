# 🛍️ Catálogo de Productos M-irai

Sistema multi client completo de catálogo web con gestión de productos, importación Excel, filtros avanzados y más.

## ⚡ Inicio Rápido

### 1. Ejecutar el Servidor
```bash
python manage.py runserver
```

### 2. Acceder al Admin
```
URL: http://localhost:8000/admin/
```

### 3. Configurar el Sitio
1. **Configuración del Sitio** → Configurar banner, redes sociales y WhatsApp
2. **Categorías** → Crear categorías de productos
3. **Productos** → Agregar productos (manual o importar Excel)

## 📁 Importar Productos desde Excel

### Paso 1: Preparar el archivo Excel
Usa el archivo `ejemplo_importacion_productos.csv` como plantilla con estas columnas:

- `id` (opcional para nuevos, obligatorio para actualizar)
- `codigo_sku` (opcional)
- `nombre` (obligatorio)
- `categoria` (obligatorio - debe existir)
- `descripcion` (opcional)
- `descripcion_corta` (opcional)
- `precio` (obligatorio)
- `precio_oferta` (opcional)
- `entrega_inmediata` (TRUE/FALSE)
- `a_pedido` (TRUE/FALSE)
- `en_oferta` (TRUE/FALSE)
- `es_destacado` (TRUE/FALSE - para página principal)
- `activo` (TRUE/FALSE)

### Paso 2: Importar
1. Admin → **Productos** → Botón **"IMPORTAR"**
2. Seleccionar archivo Excel/CSV
3. Revisar vista previa
4. Confirmar importación

### Paso 3: Actualizar Precios
Para actualizar solo precios de productos existentes:
1. Exporta los productos actuales
2. Modifica solo la columna `precio` (mantén los `id`)
3. Importa de nuevo

## 🎯 Características Principales

### ✅ Productos Destacados
- Marca productos como "Destacado en Home" para que aparezcan en la página principal
- Controla el orden con el campo "Orden destacado"

### ✅ Filtros Dinámicos
Los clientes pueden filtrar por:
- Categoría
- Entrega Inmediata
- A Pedido
- En Oferta
- Búsqueda por nombre/descripción

### ✅ Multimedia
- Imagen principal (obligatoria)
- Múltiples imágenes adicionales
- Videos (subir archivos o URLs de YouTube)

### ✅ Gestión Autónoma
El cliente puede:
- Agregar/editar productos desde el admin
- Importar/exportar Excel para actualización masiva
- Subir imágenes y videos
- Modificar precios rápidamente desde el listado
- Configurar banner y redes sociales

### ✅ Integración WhatsApp
- Botón flotante en todas las páginas
- Mensaje personalizable
- Incluye información del producto en consultas

## 🌐 URLs del Sitio

- **Home**: `/` - Productos destacados y categorías
- **Catálogo**: `/productos/` - Todos los productos con filtros
- **Categoría**: `/productos/categoria/<slug>/` - Productos por categoría
- **Detalle**: `/producto/<slug>/` - Detalle completo del producto

## 🔧 API REST

- **GET** `/api/productos/` - Listar productos
- **GET** `/api/productos/destacados/` - Solo destacados
- **GET** `/api/productos/ofertas/` - Solo ofertas
- **GET** `/api/productos/<id>/` - Detalle de producto
- **GET** `/api/categorias/` - Listar categorías
- **GET** `/api/configuracion/` - Configuración del sitio

### Filtros API
```
/api/productos/?categoria=1&en_oferta=true&search=notebook&ordering=-precio
```

## 📝 Comandos Útiles

```bash
# Generar slugs para productos existentes
python manage.py generar_slugs

# Crear superusuario
python manage.py createsuperuser

# Recolectar archivos estáticos
python manage.py collectstatic

# Backup de productos
python manage.py dumpdata product > backup.json

# Restaurar backup
python manage.py loaddata backup.json
```

## 📂 Estructura del Proyecto

```
M-irai/
├── packages/product/          # App de productos
│   ├── models.py             # Modelos de BD
│   ├── admin.py              # Configuración del admin
│   ├── views.py              # Vistas web y API
│   ├── serializers.py        # Serializers API
│   └── management/commands/  # Comandos personalizados
├── templates/                # Plantillas HTML
│   ├── base.html            # Plantilla base
│   └── product/             # Plantillas de productos
├── media/                    # Imágenes y videos subidos
├── static/                   # Archivos estáticos
└── GUIA_USO_CATALOGO.md     # Documentación completa
```

## 🎨 Personalización

### Cambiar Colores
Edita `templates/base.html` → Sección `<style>` → Variables CSS:
```css
--primary-color: #007bff;
--secondary-color: #6c757d;
--success-color: #28a745;
```

### Modificar Textos
- Banner: Admin → Configuración del Sitio → Banner Principal
- Footer: Editar `templates/base.html`

## 📚 Documentación Completa

Ver archivo: **GUIA_USO_CATALOGO.md**

## ✅ Checklist de Configuración

1. ✓ Migraciones aplicadas
2. ✓ Modelos creados
3. ✓ Admin configurado
4. ✓ Vistas y templates listos
5. ✓ API REST funcionando
6. ✓ Sistema de importación Excel
7. ✓ Filtros y búsqueda
8. ✓ WhatsApp y redes sociales

## 🚀 Próximos Pasos

1. Accede al admin: `http://localhost:8000/admin/`
2. Configura "Configuración del Sitio"
3. Crea categorías
4. Importa productos usando el archivo ejemplo
5. Marca algunos como destacados
6. ¡Visita tu catálogo en `http://localhost:8000/`!

## 📚 Configuración con AWS S3

1. Crea un bucket en S3
2. Configura las credenciales de acceso en tu archivo `.env`
3. Configura las variables de entorno `AWS_STORAGE_BUCKET_NAME` y `AWS_S3_ENDPOINT_URL` en tu archivo `.env`

### Comandos útiles
1. Ejecutar en docker: 
```bash
docker run --rm -it -p 4566:4566 -p 4510-4559:4510-4559 -e SERVICES=s3 localstack/localstack
```
2. Crear bucket:
```bash
aws s3 mb s3://media-bucket-local --endpoint-url=http://localhost:4566 --profile=localstack
```

3. Listar buckets
```bash
aws s3 mb s3://media-bucket-local --endpoint-url=http://localhost:4566 --profile=localstack
```

---

## 🏢 Configuración de Tenants

El sistema utiliza `django-tenants` para soportar multi-tenancy. Esto permite gestionar múltiples esquemas de base de datos para diferentes clientes.

### Configuración Básica
1. **Modelos de Tenants**:
   - `Client`: Define los clientes y sus esquemas.
   - `Domain`: Define los dominios asociados a cada cliente.
2. **Configuración en `settings`**:
   - `TENANT_MODEL = "customers.Client"`
   - `TENANT_DOMAIN_MODEL = "customers.Domain"`
   - Middleware: `django_tenants.middleware.main.TenantMainMiddleware`
   - Router de base de datos: `django_tenants.routers.TenantSyncRouter`

### Migraciones
Ejecuta las migraciones para aplicar los cambios en la base de datos:
```bash
python manage.py migrate_schemas --shared
```

---

## 🐳 Despliegue con Docker

El sistema está preparado para ejecutarse en contenedores Docker. A continuación, se describe cómo configurarlo:

### 1. Construir y Levantar los Contenedores
```bash
docker-compose up --build
```

### 2. Servicios Configurados
- **Base de Datos**: PostgreSQL con soporte para esquemas de tenants.
- **Aplicación Web**: Servida con Gunicorn.

### 3. Variables de Entorno
Asegúrate de configurar las siguientes variables en un archivo `.env`:
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `DJANGO_SETTINGS_MODULE=M_irai.settings.dev`

### 4. Verificar el Despliegue
Accede a la aplicación en `http://localhost:8000` y verifica que los tenants estén funcionando correctamente.

---

**¡El sistema está listo para usar!** 🎉

Para más detalles, consulta **GUIA_USO_CATALOGO.md**
