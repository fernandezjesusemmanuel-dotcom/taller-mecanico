import os
import django
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from taller.models import Vehiculo, OrdenReparacion, Repuesto, DetalleOrden


def poblar():
    campos_repuesto = {f.name for f in Repuesto._meta.fields}
    campos_orden = {f.name for f in OrdenReparacion._meta.fields}
    campos_vehiculo = {f.name for f in Vehiculo._meta.fields}

    # 1. Crear Repuestos e Insumos
    repuestos_demo = [
        {'nombre': 'Kit Distribución Peugeot 1.6 16v', 'stock_actual': 4, 'stock_minimo': 2, 'precio': Decimal('85000.00')},
        {'nombre': 'Pastillas de Freno Delanteras Bosch', 'stock_actual': 1, 'stock_minimo': 4, 'precio': Decimal('32000.00')},
        {'nombre': 'Aceite Sintético 5W40 (Bidón 4L)', 'stock_actual': 2, 'stock_minimo': 5, 'precio': Decimal('48000.00')},
        {'nombre': 'Amortiguadores Delanteros Gas', 'stock_actual': 6, 'stock_minimo': 2, 'precio': Decimal('110000.00')},
        {'nombre': 'Batería 12x75 Reforzada', 'stock_actual': 1, 'stock_minimo': 3, 'precio': Decimal('145000.00')},
        {'nombre': 'Filtro de Aire y Habitáculo', 'stock_actual': 10, 'stock_minimo': 3, 'precio': Decimal('18500.00')},
    ]

    repuestos_map = {}
    for r_data in repuestos_demo:
        defaults = {'activo': True}
        if 'stock_actual' in campos_repuesto:
            defaults['stock_actual'] = r_data['stock_actual']
        if 'stock_minimo_alerta' in campos_repuesto:
            defaults['stock_minimo_alerta'] = r_data['stock_minimo']
        elif 'stock_minimo' in campos_repuesto:
            defaults['stock_minimo'] = r_data['stock_minimo']
        if 'precio' in campos_repuesto:
            defaults['precio'] = r_data['precio']

        repuesto_obj, _ = Repuesto.objects.update_or_create(
            nombre=r_data['nombre'],
            defaults=defaults,
        )
        repuestos_map[r_data['nombre']] = repuesto_obj

    # 2. Flota de vehículos con diagnóstico y repuestos asociados
    flota_demo = [
        {
            'patente': 'KBH106',
            'marca': 'Peugeot',
            'modelo': '207 XS Compact',
            'anio': 2012,
            'dueño_nombre': 'Jesús Fernández',
            'dueño_telefono': '2615550101',
            'estado': 'EN_REPARACION',
            'mano_de_obra': Decimal('48000.00'),
            'total_estimado': Decimal('165000.00'),
            'horas_estimadas': Decimal('3.5'),
            'diagnostico': 'Cambio de kit de distribución completo, revisión de pastillas de freno delanteras y escaneo electrónico OBC. [PRESUPUESTO APROBADO]',
            'repuestos': [
                ('Kit Distribución Peugeot 1.6 16v', 1),
                ('Pastillas de Freno Delanteras Bosch', 1),
            ],
        },
        {
            'patente': 'AF450XZ',
            'marca': 'Toyota',
            'modelo': 'Hilux SRX Pickup',
            'anio': 2022,
            'dueño_nombre': 'Martín Gómez',
            'dueño_telefono': '2615550102',
            'estado': 'DIAGNOSTICO',
            'mano_de_obra': Decimal('70000.00'),
            'total_estimado': Decimal('290000.00'),
            'horas_estimadas': Decimal('5.0'),
            'diagnostico': 'Revisión de suspensión delantera, reemplazo de amortiguadores, alineación 3D y control de transmisión.',
            'repuestos': [
                ('Amortiguadores Delanteros Gas', 2),
            ],
        },
        {
            'patente': 'AD892KL',
            'marca': 'Renault',
            'modelo': 'Duster 4WD SUV',
            'anio': 2019,
            'dueño_nombre': 'Lucía Quiroga',
            'dueño_telefono': '2615550103',
            'estado': 'REPUESTOS',
            'mano_de_obra': Decimal('50000.00'),
            'total_estimado': Decimal('195000.00'),
            'horas_estimadas': Decimal('4.0'),
            'diagnostico': 'Reemplazo de batería 12V, prueba de alternador y control de sonda lambda en escape. [AVISO ACTIVO]',
            'repuestos': [
                ('Batería 12x75 Reforzada', 1),
            ],
        },
        {
            'patente': 'AE123BC',
            'marca': 'Volkswagen',
            'modelo': 'Vento 2.0 TSI',
            'anio': 2020,
            'dueño_nombre': 'Carlos Salman',
            'dueño_telefono': '2615550104',
            'estado': 'LISTO',
            'mano_de_obra': Decimal('53500.00'),
            'total_estimado': Decimal('120000.00'),
            'horas_estimadas': Decimal('0.5'),
            'diagnostico': 'Service completo de fluidos, cambio de filtros y verificación de frenos ABS finalizada. [PRESUPUESTO APROBADO]',
            'repuestos': [
                ('Aceite Sintético 5W40 (Bidón 4L)', 1),
                ('Filtro de Aire y Habitáculo', 1),
            ],
        },
    ]

    estados_validos = [c[0] for c in OrdenReparacion._meta.get_field('estado').choices]

    for item in flota_demo:
        vehiculo_defaults = {
            'marca': item['marca'],
            'modelo': item['modelo'],
            'dueño_nombre': item['dueño_nombre'],
        }
        if 'anio' in campos_vehiculo:
            vehiculo_defaults['anio'] = item['anio']
        if 'dueño_telefono' in campos_vehiculo:
            vehiculo_defaults['dueño_telefono'] = item['dueño_telefono']

        vehiculo, _ = Vehiculo.objects.update_or_create(
            patente=item['patente'],
            defaults=vehiculo_defaults,
        )

        estado_elegido = item['estado']
        if estado_elegido == 'EN_REPARACION' and 'EN_REPARACION' not in estados_validos and 'REPARACION' in estados_validos:
            estado_elegido = 'REPARACION'

        orden_defaults = {
            'estado': estado_elegido,
            'total_estimado': item['total_estimado'],
        }
        if 'diagnostico_preliminar' in campos_orden:
            orden_defaults['diagnostico_preliminar'] = item['diagnostico']
        elif 'diagnostico' in campos_orden:
            orden_defaults['diagnostico'] = item['diagnostico']

        if 'mano_de_obra' in campos_orden:
            orden_defaults['mano_de_obra'] = item['mano_de_obra']
        if 'horas_estimadas' in campos_orden:
            orden_defaults['horas_estimadas'] = item['horas_estimadas']

        orden = OrdenReparacion.objects.filter(vehiculo=vehiculo).first()
        if orden:
            for k, v in orden_defaults.items():
                setattr(orden, k, v)
            orden.save()
        else:
            orden = OrdenReparacion.objects.create(vehiculo=vehiculo, **orden_defaults)

        # 3. Vincular los repuestos usados a la orden (DetalleOrden)
        for nombre_rep, cant in item['repuestos']:
            rep_obj = repuestos_map[nombre_rep]
            DetalleOrden.objects.update_or_create(
                orden=orden,
                repuesto=rep_obj,
                defaults={
                    'cantidad': cant,
                    'precio_unitario': rep_obj.precio,
                },
            )

    print(">>> Flota, diagnósticos y repuestos usados cargados con éxito.")


if __name__ == '__main__':
    poblar()