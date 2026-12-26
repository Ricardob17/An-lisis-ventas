import pandas as pd
from pandas.api.types import CategoricalDtype

df = pd.read_csv('02_cleaning/ventas_limpias.csv', parse_dates=['date'])

orden_dia = CategoricalDtype(
    categories=['Morning', 'Afternoon', 'Evening', 'Night', 'Midnight'],
    ordered=True
)
df['time_of_sale'] = df['time_of_sale'].astype(orden_dia)

# --- RESUMEN GENERAL ---
resumen = {
    'total_vendido': df['transaction_amount'].sum(),
    'total_ordenes': df['order_id'].nunique(),
    'total_unidades': df['quantity'].sum(),
    'ticket_promedio': df['transaction_amount'].mean(),
    'ticket_mediana': df['transaction_amount'].median(),
    'fecha_inicio': df['date'].min(),
    'fecha_fin': df['date'].max(),
}

for clave, valor in resumen.items():
    print(clave, ':', valor)

""" 
Se convierte solo time_of_sale a categoria ordenada para que los agrupados respeten el orden del dia (Morning a Midnight) y no el orden alfabetico.
Las demas columnas de texto no tienen orden natural, por lo que agruparlas como texto da el mismo resultado.
"""


# --- POR PRODUCTO ---
por_producto = df.groupby('item_name').agg(
    ordenes=('order_id', 'nunique'),
    unidades=('quantity', 'sum'),
    total_vendido=('transaction_amount', 'sum'),
    ticket_promedio=('transaction_amount', 'mean')
).sort_values('total_vendido', ascending=False)

por_producto['participacion_%'] = (
    por_producto['total_vendido'] / por_producto['total_vendido'].sum() * 100
).round(2)

print(por_producto)
"""
 el ingreso depende del precio de Sandwich, pero el tráfico lo trae Cold Coffee.
"""



# --- POR MOMENTO DEL DIA ---
por_momento = df.groupby('time_of_sale', observed=True).agg(
    ordenes=('order_id', 'nunique'),
    unidades=('quantity', 'sum'),
    total_vendido=('transaction_amount', 'sum'),
    ticket_promedio=('transaction_amount', 'mean')
)

por_momento['participacion_%'] = (
    por_momento['total_vendido'] / por_momento['total_vendido'].sum() * 100
).round(2)

print(por_momento)
"""
No hay una hora pico clara. Todo está entre 18.43% y 22.55%
 la diferencia no está en cuánta gente llega, está en cuánto compra cada uno.
"""




# --- POR TIPO DE TRANSACCION Y RECIBIDO POR ---
for columna in ['transaction_type', 'received_by']:
    tabla = df.groupby(columna).agg(
        ordenes=('order_id', 'nunique'),
        total_vendido=('transaction_amount', 'sum'),
        ticket_promedio=('transaction_amount', 'mean')
    )
    tabla['participacion_%'] = (
        tabla['total_vendido'] / tabla['total_vendido'].sum() * 100
    ).round(2)
    print('\n', columna)
    print(tabla)

print('\nCruce:')
print(pd.crosstab(df['transaction_type'], df['received_by']))
"""
Limitacion: 107 ordenes (10.7%) registran transaction_type = Unknown,
equivalentes al 11.55% del total vendido. Se reportan por separado,
no se imputan a Cash ni Online por falta de fuente que lo respalde.

received_by no sirve para identificar a nadie, solo dice Mr. y Mrs., sin nombre. Está repartido casi 50/50
Sirve para decir "se reparte parejo", pero no para evaluar desempeño de una persona.
"""



# --- POR MES ---
df['mes'] = df['date'].dt.to_period('M')

por_mes = df.groupby('mes').agg(
    ordenes=('order_id', 'nunique'),
    unidades=('quantity', 'sum'),
    total_vendido=('transaction_amount', 'sum'),
    ticket_promedio=('transaction_amount', 'mean')
)
print(por_mes)


# --- POR QUE SUBIO EL TICKET EN 2023 ---
df['periodo'] = df['date'].dt.year

comparacion = df.groupby('periodo').agg(
    ordenes=('order_id', 'nunique'),
    unidades_por_orden=('quantity', 'mean'),
    precio_promedio=('item_price', 'mean'),
    ticket_promedio=('transaction_amount', 'mean')
)

print(comparacion.round(2))

print('\nMezcla de productos por ano (% de ordenes):')
mezcla = pd.crosstab(df['periodo'], df['item_name'], normalize='index') * 100
print(mezcla.round(1))
"""
El ticket promedio de ene-mar 2023 (313.60) supera al de abr-dic 2022
(262.16) por mayor cantidad por orden y mezcla hacia productos de
mayor precio, principalmente Frankie. No se concluye crecimiento
anual: 2023 solo cubre 3 meses contra 9 meses de 2022, por lo que
puede tratarse de estacionalidad o variacion de la muestra.
"""




    # --- EXPORTAR RESULTADOS ---
resumen_df = pd.DataFrame([resumen])

por_mes_export = por_mes.reset_index()
por_mes_export['mes'] = por_mes_export['mes'].astype(str)

with pd.ExcelWriter('03_transformed/resumen_ventas.xlsx', engine='openpyxl') as writer:
    resumen_df.to_excel(writer, sheet_name='Resumen', index=False)
    por_producto.to_excel(writer, sheet_name='Por_producto')
    por_momento.to_excel(writer, sheet_name='Por_momento')
    por_mes_export.to_excel(writer, sheet_name='Por_mes', index=False)

print('Excel guardado')

print(df.dtypes)