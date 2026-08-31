from django.contrib import admin
from .models import Cliente, Servicio, Cita, Pago

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    search_fields = ("nombre",)
    
@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio", "duracion_min")
    ordering = ("-precio",)
    
@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("cliente", "servicio", "estado")
    ordering = ("estado",)
    
@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('cita', 'monto', 'metodo_pago')
    search_fields = ('cita__cliente__nombre', 'cita__servicio__nombre')
    ordering = ('monto',)