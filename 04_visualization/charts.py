import pandas as pd
import matplotlib.pyplot as plt

por_producto = pd.read_excel(
    '03_transformed/resumen_ventas.xlsx',
    sheet_name='Por_producto'
)

plt.figure(figsize=(10, 6))
barras = plt.bar(
    por_producto['item_name'],
    por_producto['total_vendido']
)

plt.title('Total vendido por producto')
plt.xlabel('Producto')
plt.ylabel('Total vendido')
plt.xticks(rotation=30, ha='right')

# Valor encima de cada barra
for barra in barras:
    plt.text(
        barra.get_x() + barra.get_width() / 2,
        barra.get_height(),
        f"{barra.get_height():,.0f}",
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.savefig('04_visualization/01_total_por_producto.png', dpi=150)
plt.show()

print('Grafico guardado')




# --- GRAFICO 2: POR MOMENTO DEL DIA ---
por_momento = pd.read_excel(
    '03_transformed/resumen_ventas.xlsx',
    sheet_name='Por_momento'
)

plt.figure(figsize=(10, 6))
barras = plt.bar(
    por_momento['time_of_sale'],
    por_momento['total_vendido']
)

plt.title('Total vendido por momento del dia')
plt.xlabel('Momento del dia')
plt.ylabel('Total vendido')

for barra in barras:
    plt.text(
        barra.get_x() + barra.get_width() / 2,
        barra.get_height(),
        f"{barra.get_height():,.0f}",
        ha='center', va='bottom'
    )

plt.tight_layout()
plt.savefig('04_visualization/02_total_por_momento.png', dpi=150)
plt.show()

# --- GRAFICO 3: TENDENCIA POR MES ---
por_mes = pd.read_excel(
    '03_transformed/resumen_ventas.xlsx',
    sheet_name='Por_mes'
)

plt.figure(figsize=(12, 6))
plt.plot(
    por_mes['mes'].astype(str),
    por_mes['total_vendido'],
    marker='o'
)

plt.title('Total vendido por mes')
plt.xlabel('Mes')
plt.ylabel('Total vendido')
plt.xticks(rotation=45, ha='right')
plt.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('04_visualization/03_total_por_mes.png', dpi=150)
plt.show()

print('Graficos guardados')