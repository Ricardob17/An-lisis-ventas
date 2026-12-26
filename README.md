# Analisis de ventas de comida

Proyecto de analisis de datos con Python para identificar que productos
y momentos del dia generan mas ventas, y como cambio el ticket promedio
entre 2022 y 2023.

## Hallazgos principales

- Sandwich es el producto que mas ingresos genera.
- Night es el momento del dia con mayor venta.
- El ticket promedio paso de 262.16 en 2022 a 313.60 en 2023.
- El aumento se explica por mas unidades por orden (7.98 a 8.69) y por
  una mezcla hacia productos de mayor precio, principalmente Frankie,
  que paso de 12.3% a 18.5% de las ordenes.

## Limitacion importante

2023 solo incluye enero a marzo y 2022 incluye abril a diciembre,
por lo que no se concluye crecimiento anual. La diferencia puede
deberse a estacionalidad o a la muestra.

## Herramientas

- Python
- pandas
- matplotlib
- openpyxl

## Estructura del proyecto

    01_raw/              Datos originales sin modificar
    02_clean/            Datos limpios
    03_transformed/      Tablas resumen y Excel de resultados
    04_visualization/    Graficos del analisis
    05_report/           Reporte final con conclusiones

## Como ejecutarlo

1. Instalar dependencias: `pip install pandas matplotlib openpyxl`
2. Ejecutar el script de limpieza
3. Ejecutar `03_transformed/transform.py`
4. Ejecutar `04_visualization/charts.py`
5. Revisar `05_report/reporte.md`