from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Cita, Cliente, Servicio

def servicios_iva(request):
    texto = "Servicios con IVA:\n\n"
    for servicio in Servicio.objects.all():
        precio_iva = int(servicio.precio * 1.19)
        texto += f"{servicio.nombre}: Base ${servicio.precio} - Con IVA ${precio_iva}\n"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def total_pagado(request, numero):
    try:
        cita = Cita.objects.get(id=numero)
        total = 0
        
        for pago in cita.pagos.all():
            total += pago.monto
            
        texto = f"Cita N° {numero} - Cliente: {cita.cliente.nombre}\nTotal pagado: ${total}"
        return HttpResponse(texto, content_type="text/plain; charset=utf-8")
    except Cita.DoesNotExist:
        return HttpResponse("Error: La cita no existe.", status=404)

def lista_servicios(request):
    texto = "Catálogo de servicios\n\n"
    for servicio in Servicio.objects.all():
        texto += f"{servicio.nombre} - Precio: ${servicio.precio} - Duración: {servicio.duracion_min} min\n"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def resumen_servicios(request):
    suma = 0
    cantidad = 0
    precio_mayor = 0

    for servicio in Servicio.objects.all():
        suma += servicio.precio
        cantidad += 1
        if servicio.precio > precio_mayor:
            precio_mayor = servicio.precio

    if cantidad == 0:
        texto = "No hay servicios registrados."
    else:
        promedio = round(suma / cantidad)
        texto = (
            f"Cantidad de servicios: {cantidad}\n"
            f"Precio promedio: ${promedio}\n"
            f"Precio más caro: ${precio_mayor}"
        )
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def lista_citas(request):
    texto = "Listado de citas\n\n"
    for cita in Cita.objects.all():
        texto += f"{cita.cliente.nombre} - {cita.servicio.nombre} - Estado: {cita.estado}\n"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def ingresos_facturados(request):
    total = 0
    for cita in Cita.objects.all():
        if cita.estado == "atendida":
            total += cita.servicio.precio
    return HttpResponse(f"Total facturado: ${total}", content_type="text/plain; charset=utf-8")

def citas_pendientes(request):
    cantidad = 0
    detalle = ""
    for cita in Cita.objects.all():
        if cita.estado == "pendiente":
            cantidad += 1
            detalle += f"- {cita.cliente.nombre} ({cita.servicio.nombre})\n"

    if cantidad == 0:
        texto = "No hay citas pendientes."
    else:
        texto = f"Cantidad de citas pendientes: {cantidad}\n\n{detalle}"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def servicios_economicos(request):
    umbral = 20000
    detalle = ""
    for servicio in Servicio.objects.all():
        if servicio.precio < umbral:
            detalle += f"{servicio.nombre} - Precio: ${servicio.precio}\n"

    if detalle == "":
        texto = f"No hay servicios bajo ${umbral}."
    else:
        texto = f"Servicios menores a ${umbral}:\n\n{detalle}"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def mensaje_estado(request, numero):
    try:
        cita = Cita.objects.get(id=numero)
        if cita.estado == "pendiente":
            mensaje = "La cita está pendiente de confirmación."
        elif cita.estado == "confirmada":
            mensaje = "La cita está confirmada y lista para realizarse."
        else:
            mensaje = "La cita ya fue atendida."
        return HttpResponse(mensaje, content_type="text/plain; charset=utf-8")
    except Cita.DoesNotExist:
        return HttpResponse("Error: No existe una cita con ese número.", status=404)

def detalle_cita(request, numero):
    try:
        cita = Cita.objects.get(id=numero)
        total_pagado = 0
        detalle_pagos = ""

        for pago in cita.pagos.all():
            total_pagado += pago.monto
            detalle_pagos += f"- ${pago.monto} mediante {pago.metodo}\n"

        if detalle_pagos == "":
            detalle_pagos = "- No registra pagos.\n"

        saldo = cita.servicio.precio - total_pagado
        if saldo <= 0:
            mensaje_saldo = "La cita está completamente pagada."
        else:
            mensaje_saldo = f"Saldo pendiente: ${saldo}"

        texto = (
            f"Cita N° {cita.id} | Cliente: {cita.cliente.nombre}\n"
            f"Servicio: {cita.servicio.nombre} | Fecha: {cita.fecha_hora}\n"
            f"Estado: {cita.estado} | Precio: ${cita.servicio.precio}\n\n"
            f"Pagos:\n{detalle_pagos}\nTotal pagado: ${total_pagado}\n{mensaje_saldo}"
        )
        return HttpResponse(texto, content_type="text/plain; charset=utf-8")
    except Cita.DoesNotExist:
        return HttpResponse("Error: No existe una cita con ese número.", status=404)

def tiempo_agendado(request):
    total_minutos = 0
    for cita in Cita.objects.all():
        if cita.estado == "confirmada":
            total_minutos += cita.servicio.duracion_min

    horas = total_minutos // 60
    minutos = total_minutos % 60
    texto = f"Tiempo confirmado: {total_minutos} minutos\nEquivalente: {horas} horas y {minutos} minutos"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def citas_por_cliente(request):
    texto = "Citas por cliente\n\n"
    for cliente in Cliente.objects.all():
        cantidad = 0
        for cita in cliente.citas.all():
            cantidad += 1
            
        marca = " *" if cantidad > 1 else ""
        texto += f"{cliente.nombre}: {cantidad} citas{marca}\n"
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def informe_general(request):
    total_citas = 0
    pendientes = 0
    confirmadas = 0
    atendidas = 0
    total_pagado = 0
    pendiente_cobro = 0

    for cita in Cita.objects.all():
        total_citas += 1
        if cita.estado == "pendiente":
            pendientes += 1
        elif cita.estado == "confirmada":
            confirmadas += 1
        else:
            atendidas += 1

        pagado_cita = 0
        for pago in cita.pagos.all():
            pagado_cita += pago.monto
            total_pagado += pago.monto

        saldo = cita.servicio.precio - pagado_cita
        if saldo > 0:
            pendiente_cobro += saldo

    texto = (
        f"Total de citas: {total_citas}\n"
        f"Pendientes: {pendientes} | Confirmadas: {confirmadas} | Atendidas: {atendidas}\n"
        f"Total pagado general: ${total_pagado}\n"
        f"Total pendiente de cobro: ${pendiente_cobro}"
    )
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")

def servicios_populares(request):
    texto = "Servicios más solicitados\n\n"
    mas_solicitado = None
    mayor_cantidad = -1

    for servicio in Servicio.objects.all():
        cantidad = 0
        for cita in Cita.objects.all():
            if cita.servicio_id == servicio.id:
                cantidad += 1

        texto += f"{servicio.nombre}: {cantidad} citas\n"

        if cantidad > mayor_cantidad:
            mayor_cantidad = cantidad
            mas_solicitado = servicio

    if mas_solicitado is None:
        texto += "\nNo hay servicios registrados."
    elif mayor_cantidad == 0:
        texto += "\nNingún servicio tiene citas."
    else:
        texto += f"\nMás solicitado: {mas_solicitado.nombre} ({mayor_cantidad} citas)."
        
    return HttpResponse(texto, content_type="text/plain; charset=utf-8")
