from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from rest_framework import viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import DjangoModelPermissions

from .models import Categoria, Producto, Cliente, Pedido, DetallePedido
from .forms import (
    ProductoForm,
    CategoriaForm,
    ClienteForm,
    PedidoForm,
    CambiarEstadoForm,
    RegistroUsuarioForm,
    FormularioGrupo,
)
from .serializer import (
    CategoriaSerializer,
    ProductoSerializer,
    ClienteSerializer,
    PedidoSerializer,
    DetallePedidoSerializer,
)


# ==============================================================================
# 1. Página de Inicio y Vistas Principales (Vista pública obligatoria)
# ==============================================================================

def bienvenida(request):
    """
    Vista pública principal de la aplicación Tienda Online.
    Presenta la interfaz de navegación, catálogo de módulos y acceso a los CRUDs.
    """
    request.session['mensaje_bienvenida'] = '¡Bienvenido a Tienda Online!'

    titulo_proyecto = 'Tienda Online'
    subtitulo = 'API & Comercio Electrónico'
    numero_proyecto = 8
    servidor_activo = True
    descripcion_sistema = (
        'Sistema digital para la gestión de productos, categorías, clientes y pedidos. '
        'Selecciona una entidad para gestionar su CRUD completo mediante Vistas Basadas en Clases (CBV).'
    )

    modulos = [
        {
            'id': 1,
            'nombre': 'Catálogo de Productos',
            'icono': '📦',
            'descripcion': 'CRUD completo de inventario, precios, stock y eliminación.',
            'url': '/productos/',
            'color': 'blue',
            'color_clase': 'bg-blue-600',
            'hover_clase': 'hover:bg-blue-700',
            'borde_clase': 'border-blue-100',
            'activo': True,
        },
        {
            'id': 2,
            'nombre': 'Categorías',
            'icono': '🏷️',
            'descripcion': 'Gestión y clasificación de familias de productos.',
            'url': '/categorias/',
            'color': 'indigo',
            'color_clase': 'bg-indigo-600',
            'hover_clase': 'hover:bg-indigo-700',
            'borde_clase': 'border-indigo-100',
            'activo': True,
        },
        {
            'id': 3,
            'nombre': 'Clientes',
            'icono': '👥',
            'descripcion': 'Administración de clientes, correos y direcciones.',
            'url': '/clientes/',
            'color': 'purple',
            'color_clase': 'bg-purple-600',
            'hover_clase': 'hover:bg-purple-700',
            'borde_clase': 'border-purple-100',
            'activo': True,
        },
        {
            'id': 4,
            'nombre': 'Ventas y Pedidos',
            'icono': '🛒',
            'descripcion': 'Seguimiento de pedidos, estados de entrega y montos totales.',
            'url': '/pedidos/',
            'color': 'emerald',
            'color_clase': 'bg-emerald-600',
            'hover_clase': 'hover:bg-emerald-700',
            'borde_clase': 'border-emerald-100',
            'activo': True,
        },
    ]

    contexto = {
        'titulo': titulo_proyecto,
        'subtitulo': subtitulo,
        'numero_proyecto': numero_proyecto,
        'servidor_activo': servidor_activo,
        'descripcion': descripcion_sistema,
        'modulos': modulos,
        'total_modulos': len(modulos),
        'total_productos': Producto.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_pedidos': Pedido.objects.count(),
        'mensaje_sesion': request.session.get('mensaje_bienvenida', ''),
    }

    return render(request, 'tienda_online/bienvenida.html', contexto)


def error_404(request, exception=None, *args, **kwargs):
    """
    Vista personalizada para manejar errores HTTP 404.
    """
    contexto = {
        'titulo_error': 'Error 404',
        'mensaje_error': 'Página o función no disponible en Tienda Online',
        'descripcion_error': 'Esta función de la Tienda Online aún está en etapa de desarrollo o la ruta no existe.',
    }
    return render(request, '404.html', contexto, status=404)


def error_403(request, exception=None, *args, **kwargs):
    contexto = {
        'titulo_error': 'Error 403',
        'mensaje_error': 'No tienes permisos para realizar esta acción.',
    }
    return render(request, '403.html', contexto, status=403)


# CRUD mediante FBV (Funciones) para Categoria
@login_required
@permission_required('tienda_online.view_categoria', raise_exception=True)
def categoria_fbv_list(request):
    categorias = Categoria.objects.all().order_by('nombre')
    return render(request, 'tienda_online/categorias/categoria_list.html', {'categorias': categorias})


@login_required
@permission_required('tienda_online.view_categoria', raise_exception=True)
def categoria_fbv_detail(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    return render(request, 'tienda_online/categorias/categoria_detail.html', {'categoria': categoria})


@login_required
@permission_required('tienda_online.add_categoria', raise_exception=True)
def categoria_fbv_create(request):
    form = CategoriaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Categoría creada mediante FBV.")
        return redirect('categoria_fbv_list')
    return render(request, 'tienda_online/categorias/categoria_form.html', {'form': form})


@login_required
@permission_required('tienda_online.change_categoria', raise_exception=True)
def categoria_fbv_update(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    form = CategoriaForm(request.POST or None, instance=categoria)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Categoría actualizada mediante FBV.")
        return redirect('categoria_fbv_detail', pk=categoria.pk)
    return render(request, 'tienda_online/categorias/categoria_form.html', {'form': form})


@login_required
@permission_required('tienda_online.delete_categoria', raise_exception=True)
def categoria_fbv_delete(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, "Categoría eliminada mediante FBV.")
        return redirect('categoria_fbv_list')
    return render(request, 'tienda_online/categorias/categoria_confirm_delete.html', {'categoria': categoria})


# ==============================================================================
# 2. CRUD CBV: Entidad PRODUCTO (Evaluación 3 - Criterio 2)
# ==============================================================================

class ProductoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Producto
    template_name = 'tienda_online/productos/producto_list.html'
    context_object_name = 'object_list'
    ordering = ['-id']
    permission_required = 'tienda_online.view_producto'


class ProductoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Producto
    template_name = 'tienda_online/productos/producto_detail.html'
    context_object_name = 'producto'
    permission_required = 'tienda_online.view_producto'


class ProductoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'tienda_online/productos/producto_form.html'
    success_url = reverse_lazy('producto_list')
    permission_required = 'tienda_online.add_producto'

    def form_valid(self, form):
        messages.success(self.request, "Producto creado exitosamente.")
        return super().form_valid(form)


class ProductoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'tienda_online/productos/producto_form.html'
    success_url = reverse_lazy('producto_list')
    permission_required = 'tienda_online.change_producto'

    def form_valid(self, form):
        messages.success(self.request, "Producto actualizado correctamente.")
        return super().form_valid(form)


class ProductoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Producto
    template_name = 'tienda_online/productos/producto_confirm_delete.html'
    success_url = reverse_lazy('producto_list')
    context_object_name = 'producto'
    permission_required = 'tienda_online.delete_producto'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Producto eliminado correctamente.")
        return super().delete(request, *args, **kwargs)


class CambiarEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """
    Acción rápida para cambiar el estado habilitado de un producto vía AJAX / POST.
    """
    model = Producto
    form_class = CambiarEstadoForm
    permission_required = 'tienda_online.change_producto'

    def form_valid(self, form):
        self.object = form.save()
        return redirect('producto_list')


# Aliases para compatibilidad con evaluaciones previas
RegistroListView = ProductoListView
RegistroCreateView = ProductoCreateView
RegistroUpdateView = ProductoUpdateView
RegistroDetailView = ProductoDetailView
RegistroDeleteView = ProductoDeleteView


# ==============================================================================
# 3. CRUD CBV: Entidad CATEGORIA (Evaluación 3 - Criterio 2)
# ==============================================================================

class CategoriaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Categoria
    template_name = 'tienda_online/categorias/categoria_list.html'
    context_object_name = 'categorias'
    ordering = ['nombre']
    permission_required = 'tienda_online.view_categoria'


class CategoriaDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Categoria
    template_name = 'tienda_online/categorias/categoria_detail.html'
    context_object_name = 'categoria'
    permission_required = 'tienda_online.view_categoria'


class CategoriaCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'tienda_online/categorias/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    permission_required = 'tienda_online.add_categoria'

    def form_valid(self, form):
        messages.success(self.request, "Categoría creada exitosamente.")
        return super().form_valid(form)


class CategoriaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'tienda_online/categorias/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    permission_required = 'tienda_online.change_categoria'

    def form_valid(self, form):
        messages.success(self.request, "Categoría actualizada correctamente.")
        return super().form_valid(form)


class CategoriaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Categoria
    template_name = 'tienda_online/categorias/categoria_confirm_delete.html'
    success_url = reverse_lazy('categoria_list')
    context_object_name = 'categoria'
    permission_required = 'tienda_online.delete_categoria'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Categoría eliminada correctamente.")
        return super().delete(request, *args, **kwargs)


# ==============================================================================
# 4. CRUD CBV: Entidad CLIENTE (Evaluación 3 - Criterio 2)
# ==============================================================================

class ClienteListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Cliente
    template_name = 'tienda_online/clientes/cliente_list.html'
    context_object_name = 'clientes'
    ordering = ['-id']
    permission_required = 'tienda_online.view_cliente'


class ClienteDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Cliente
    template_name = 'tienda_online/clientes/cliente_detail.html'
    context_object_name = 'cliente'
    permission_required = 'tienda_online.view_cliente'


class ClienteCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'tienda_online/clientes/cliente_form.html'
    success_url = reverse_lazy('cliente_list')
    permission_required = 'tienda_online.add_cliente'

    def form_valid(self, form):
        messages.success(self.request, "Cliente registrado exitosamente.")
        return super().form_valid(form)


class ClienteUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'tienda_online/clientes/cliente_form.html'
    success_url = reverse_lazy('cliente_list')
    permission_required = 'tienda_online.change_cliente'

    def form_valid(self, form):
        messages.success(self.request, "Datos del cliente actualizados correctamente.")
        return super().form_valid(form)


class ClienteDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Cliente
    template_name = 'tienda_online/clientes/cliente_confirm_delete.html'
    success_url = reverse_lazy('cliente_list')
    context_object_name = 'cliente'
    permission_required = 'tienda_online.delete_cliente'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Cliente eliminado correctamente.")
        return super().delete(request, *args, **kwargs)


# ==============================================================================
# 5. CRUD CBV: Entidad PEDIDO (Evaluación 3 - Criterio 2)
# ==============================================================================

class PedidoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Pedido
    template_name = 'tienda_online/pedidos/pedido_list.html'
    context_object_name = 'pedidos'
    ordering = ['-fecha_pedido']
    permission_required = 'tienda_online.view_pedido'


class PedidoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = Pedido
    template_name = 'tienda_online/pedidos/pedido_detail.html'
    context_object_name = 'pedido'
    permission_required = 'tienda_online.view_pedido'


class PedidoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Pedido
    form_class = PedidoForm
    template_name = 'tienda_online/pedidos/pedido_form.html'
    success_url = reverse_lazy('pedido_list')
    permission_required = 'tienda_online.add_pedido'

    def form_valid(self, form):
        messages.success(self.request, "Pedido registrado exitosamente.")
        return super().form_valid(form)


class PedidoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Pedido
    form_class = PedidoForm
    template_name = 'tienda_online/pedidos/pedido_form.html'
    success_url = reverse_lazy('pedido_list')
    permission_required = 'tienda_online.change_pedido'

    def form_valid(self, form):
        messages.success(self.request, "Pedido actualizado correctamente.")
        return super().form_valid(form)


class PedidoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Pedido
    template_name = 'tienda_online/pedidos/pedido_confirm_delete.html'
    success_url = reverse_lazy('pedido_list')
    context_object_name = 'pedido'
    permission_required = 'tienda_online.delete_pedido'

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Pedido eliminado correctamente.")
        return super().delete(request, *args, **kwargs)


# ==============================================================================
# 6. Autenticación y Gestión de Sesiones
# ==============================================================================

def registro(request):
    """
    Vista FBV para el registro de nuevos usuarios mediante RegistroUsuarioForm.
    Inicia sesión automáticamente tras un registro exitoso.
    """
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registro Exitoso. ¡Bienvenido a Tienda Online!")
            return redirect('/')
        else:
            messages.error(request, "No ha sido posible registrarlo. Por favor revise el formulario por errores.")
    else:
        form = RegistroUsuarioForm()
    return render(request, 'registration/registro.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def vista_protegida(request):
    request.session['ultimo_acceso'] = 'Reciente'
    return render(request, 'tienda_online/vista_protegida.html', {
        'mensaje': 'Acceso autorizado al área protegida.',
        'usuario': request.user
    })


class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group
    success_url = reverse_lazy('grupo_list')


class GrupoListView(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'tienda_online/grupos/grupo_list.html'
    context_object_name = 'grupos'
    ordering = ['name']


class GrupoCreateView(GrupoBaseMixin, CreateView):
    permission_required = 'auth.add_group'
    form_class = FormularioGrupo
    template_name = 'tienda_online/grupos/grupo_form.html'


class GrupoUpdateView(GrupoBaseMixin, UpdateView):
    permission_required = 'auth.change_group'
    form_class = FormularioGrupo
    template_name = 'tienda_online/grupos/grupo_form.html'


class GrupoDeleteView(GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'tienda_online/grupos/grupo_confirm_delete.html'
    context_object_name = 'grupo'


# ==============================================================================
# 7. Vistas Basadas en Clases (CBV) para DRF (API REST Acumulativa)
# ==============================================================================

class APIModelPermissions(DjangoModelPermissions):
    perms_map = {
        **DjangoModelPermissions.perms_map,
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
    }


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [APIModelPermissions]


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [APIModelPermissions]


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [APIModelPermissions]


class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [APIModelPermissions]


class DetallePedidoViewSet(viewsets.ModelViewSet):
    queryset = DetallePedido.objects.all()
    serializer_class = DetallePedidoSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [APIModelPermissions]
