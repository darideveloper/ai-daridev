---
title: Informe de Auditoría Técnica
subtitle: Revisión de infraestructura, respaldos y automatizaciones — Q3 2026
author: Dari Developer
date: 22 de octubre de 2026
---

# Resumen ejecutivo

Se revisaron **14 servicios** en producción y se detectaron `3` incidencias críticas, todas relacionadas con el plan de respaldos. El resto del stack se mantiene dentro de los objetivos de nivel de servicio acordados.

> [!danger] Hallazgo crítico
> El respaldo de la base de datos no se ejecuta desde el 3 de septiembre.
> El cron apunta a un volumen que fue desmontado durante la migración, por lo que el job termina con código 0 sin copiar nada.
> Requiere acción inmediata antes del próximo despliegue.

Estado general por área:

- [x] API y balanceadores — sin hallazgos
- [x] CDN y caché — sin hallazgos
- [ ] Respaldos — requiere corrección
- [ ] Alertas — sin monitoreo activo

## Contexto

La migración a la nueva región se completó el 2 de septiembre. Durante el corte se reemplazó el volumen `/mnt/backups` por un bucket S3, pero el script de respaldo siguió apuntando a la ruta local. Ver [[Runbook de respaldos]] para el procedimiento acordado.

> [!tip] Recomendación
> Añadir un healthcheck diario que valide la antigüedad del último objeto en el bucket y alerte si supera las 24 horas.

> [!warning] Riesgo operativo
> La ventana de exposición actual es de hasta 28 días de datos.

## Métricas observadas

| Servicio | Uptime | Latencia p95 | Errores 5xx | Estado |
|:---------|-------:|-------------:|------------:|:-------|
| API principal | 99.98% | 142 ms | 0.01% | OK |
| Workers de cola | 99.72% | 380 ms | 0.42% | Degradado |
| Base de datos | 100% | 8 ms | 0% | OK |
| CDN | 99.99% | 22 ms | 0% | OK |
| Respaldo automático | — | — | — | ==Fallando== |

## Corrección propuesta

1. Repuntar el script al destino definitivo:

   ```bash
   pg_dump --format=custom --no-owner "$DATABASE_URL" \
     | aws s3 cp - "s3://backups/$(date +%F).dump"
   ```

2. Verificar la integridad del archivo antes de cerrar la tarea.
3. Registrar el resultado en el panel de operaciones.

> [!note] Nota
> El cambio no requiere ventana de mantenimiento; el job corre cada 24 horas fuera del horario de mayor tráfico.

### Validación

Se ejecutó una restauración de prueba en un entorno aislado. El archivo recuperado mantiene ~~integridad parcial~~ integridad completa[^1] y los tiempos de restauración están dentro del objetivo de 30 minutos.

## Próximos pasos

| Responsable | Tarea | Fecha límite |
|:------------|:------|:-------------|
| Infraestructura | Repuntar respaldo a S3 | 24 oct |
| Infraestructura | Añadir healthcheck diario | 26 oct |
| Operaciones | Documentar el runbook | 30 oct |

[^1]: Comparación de checksums SHA-256 sobre 12 tablas, ticket OPS-142.
