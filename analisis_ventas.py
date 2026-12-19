import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image
from matplotlib.ticker import FuncFormatter


def formato_euros(valor, posicion=None):
    return f"{valor:,.0f} €".replace(",", ".")


def main():
    archivo = Path(__file__).with_name("ventas_5000.csv")

    df = pd.read_csv(archivo, sep=";")
    df["fecha"] = pd.to_datetime(df["fecha"])
    if df.empty or df.isna().any().any() or df["pedido"].duplicated().any():
        raise ValueError("Se requiere una fila completa por pedido único.")
    if not df["fecha"].dt.year.eq(2025).all():
        raise ValueError("Este informe corresponde al ejercicio 2025.")
    if (df[["unidades", "precio_unitario"]] <= 0).any().any():
        raise ValueError("Las unidades y el precio deben ser positivos.")

    print(df.head())
    print(df.shape)

    print(df.columns)
    print(df.dtypes)
    print(df.isnull().sum())
    print(df.describe())

    df["facturacion"] = df["unidades"] * df["precio_unitario"]

    df["coste_total"] = df["unidades"] * df["coste_unitario"]

    df["beneficio_bruto"] = df["facturacion"] - df["coste_total"]

    df["margen_porcentual"] = (df["beneficio_bruto"] / df["facturacion"]) * 100

    print(df.head())
    print(df.shape)

    facturacion_total = df["facturacion"].sum()
    coste_total = df["coste_total"].sum()
    beneficio_total = df["beneficio_bruto"].sum()
    margen_global = (beneficio_total / facturacion_total) * 100
    ticket_medio = df["facturacion"].mean()
    unidades_vendidas = df["unidades"].sum()

    print()
    print("========== INFORME COMERCIAL 2025 ==========")
    print()

    print(f"Facturación total: {facturacion_total:,.2f} €")
    print(f"Coste total: {coste_total:,.2f} €")
    print(f"Beneficio bruto: {beneficio_total:,.2f} €")
    print(f"Margen global: {margen_global:.2f} %")
    print(f"Ticket medio: {ticket_medio:,.2f} €")
    print(f"Unidades vendidas: {unidades_vendidas:,}")

    print()
    print("============================================")


    ventas_zona = df.groupby("zona")["facturacion"].sum().sort_values(ascending=False)

    print()
    print("===== FACTURACIÓN POR ZONA =====")
    print(ventas_zona)

    ventas_comercial = df.groupby("comercial")["facturacion"].sum().sort_values(ascending=False)

    print()
    print("===== FACTURACIÓN POR COMERCIAL =====")
    print(ventas_comercial)

    beneficio_producto = df.groupby("producto")["beneficio_bruto"].sum().sort_values(ascending=False)

    print()
    print("===== BENEFICIO POR PRODUCTO =====")
    print(beneficio_producto)

    resumen_comercial = df.groupby("comercial").agg(
        facturacion=("facturacion", "sum"),
        beneficio=("beneficio_bruto", "sum"),
        unidades=("unidades", "sum"),
        operaciones=("pedido", "count"),
        ticket_medio=("facturacion", "mean")
    )

    resumen_comercial["margen"] = (
        resumen_comercial["beneficio"] /
        resumen_comercial["facturacion"]
    ) * 100

    resumen_comercial["beneficio_por_operacion"] = (
        resumen_comercial["beneficio"] /
        resumen_comercial["operaciones"]
    )

    resumen_comercial = resumen_comercial.sort_values(
        "facturacion", ascending=False
    )
    print()
    print("==== RENDIMIENTO COMERCIAL ====")
    print(resumen_comercial.round(2).to_string())

    ventas_altas = df[df["facturacion"] > 3000]

    print()
    print("===== VENTAS SUPERIORES A 3.000 € =====")
    print(ventas_altas.head())
    print(f"Total de operaciones: {len(ventas_altas)}")

    ventas_luis = df[
        (df["comercial"] == "Luis") &
        (df["margen_porcentual"] < 15)
    ]

    print()
    print("===== VENTAS DE LUIS CON BAJO MARGEN =====")
    print(ventas_luis.head())
    print(f"Total de operaciones: {len(ventas_luis)}")

    ventas_perdidas = df[df["beneficio_bruto"] < 0]

    print()
    print("===== OPERACIONES CON PÉRDIDAS =====")
    print(f"Operaciones: {len(ventas_perdidas)}")
    print(f"Pérdidas: {ventas_perdidas['beneficio_bruto'].sum():,.2f} €")

    df["mes"] = df["fecha"].dt.to_period("M")

    resumen_mensual = df.groupby("mes").agg(
        facturacion=("facturacion", "sum"),
        beneficio=("beneficio_bruto", "sum"),
        operaciones=("pedido", "count"),
        unidades=("unidades", "sum")
    )

    resumen_mensual["margen"] = (
        resumen_mensual["beneficio"] /
        resumen_mensual["facturacion"]
    ) * 100

    print()
    print("===== EVOLUCIÓN MENSUAL =====")

    resumen_mensual["crecimiento"] = (
        resumen_mensual["facturacion"].pct_change().where(
            resumen_mensual.index.to_series().diff().eq(pd.offsets.MonthEnd(1))
        ) * 100
    )

    print(resumen_mensual.round(2).to_string())

    # EVOLUCIÓN MENSUAL DE LA FACTURACIÓN

    plt.figure(figsize=(12, 6))

    meses = [
        "Ene", "Feb", "Mar", "Abr", "May", "Jun",
        "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"
    ]

    etiquetas = [
        meses[mes.month - 1]
        for mes in resumen_mensual.index
    ]

    plt.plot(
        etiquetas,
        resumen_mensual["facturacion"],
        marker="o",
        color="#17365D",
        linewidth=3,
        markersize=8
    )

    plt.title(
        "Evolución mensual de la facturación - 2025",
        fontsize=16,
        fontweight="bold",
        color="#17365D",
        pad=20
    )

    plt.ylabel("Facturación (€)")

    plt.gca().yaxis.set_major_formatter(
        FuncFormatter(formato_euros)
    )

    plt.grid(axis="y", alpha=0.2)

    plt.gca().spines["top"].set_visible(False)
    plt.gca().spines["right"].set_visible(False)

    plt.margins(y=0.15)

    plt.tight_layout()

    plt.savefig(
        archivo.with_name("evolucion_ventas.png"),
        dpi=300
    )

    # GRÁFICO DE FACTURACIÓN POR COMERCIAL

    plt.figure(figsize=(12, 6))

    barras = plt.bar(
        resumen_comercial.index,
        resumen_comercial["facturacion"],
        color="#17365D"
    )

    plt.bar_label(
        barras,
        labels=[
            formato_euros(valor)
            for valor in resumen_comercial["facturacion"]
        ],
        padding=5,
        fontsize=10,
        fontweight="bold"
    )

    plt.title(
        "Facturación por comercial - 2025",
        fontsize=16,
        fontweight="bold",
        color="#17365D",
        pad=20
    )

    plt.ylabel("Facturación (€)")
    plt.gca().yaxis.set_major_formatter(FuncFormatter(formato_euros))

    plt.ylim(0, resumen_comercial["facturacion"].max() * 1.15)

    plt.grid(axis="y", alpha=0.2)
    plt.gca().set_axisbelow(True)

    plt.gca().spines["top"].set_visible(False)
    plt.gca().spines["right"].set_visible(False)

    plt.tight_layout()

    plt.savefig(
        archivo.with_name("facturacion_comercial.png"),
        dpi=300
    )

    # BENEFICIO BRUTO POR COMERCIAL

    ranking_beneficio = resumen_comercial.sort_values(
        "beneficio", ascending=True
    )

    plt.figure(figsize=(12, 6))

    barras = plt.barh(
        ranking_beneficio.index,
        ranking_beneficio["beneficio"],
        color="#16856B"
    )

    plt.bar_label(
        barras,
        labels=[
            formato_euros(valor)
            for valor in ranking_beneficio["beneficio"]
        ],
        padding=6,
        fontsize=10,
        fontweight="bold"
    )

    plt.title(
        "Beneficio bruto por comercial - 2025",
        fontsize=16,
        fontweight="bold",
        color="#17365D",
        pad=20
    )

    plt.xlabel("Beneficio bruto (€)")

    plt.gca().xaxis.set_major_formatter(
        FuncFormatter(formato_euros)
    )

    plt.margins(x=0.20)

    plt.grid(axis="x", alpha=0.2)
    plt.gca().set_axisbelow(True)

    plt.gca().spines["top"].set_visible(False)
    plt.gca().spines["right"].set_visible(False)

    plt.tight_layout()

    plt.savefig(
        archivo.with_name("beneficio_comercial.png"),
        dpi=300
    )


    # CREAR EL ARCHIVO EXCEL

    # CONCLUSIONES EMPRESARIALES AUTOMÁTICAS

    mejor_comercial = resumen_comercial["facturacion"].idxmax()

    mejor_beneficio = resumen_comercial["beneficio"].idxmax()

    mejor_margen = resumen_comercial["margen"].idxmax()

    mejor_mes = resumen_mensual["facturacion"].idxmax()

    peor_mes = resumen_mensual["facturacion"].idxmin()


    mejor_producto = beneficio_producto.idxmax()

    peso_producto = (
        beneficio_producto.max() / beneficio_total if beneficio_total > 0 else float("nan")
    ) * 100

    print()
    print("===== CONCLUSIONES EJECUTIVAS =====")

    print(f"Mayor facturación: {mejor_comercial}")
    print(f"Mayor beneficio: {mejor_beneficio}")
    print(f"Mayor margen: {mejor_margen}")
    print(f"Mejor mes: {mejor_mes}")
    print(f"Peor mes: {peor_mes}")
    print(f"Producto con mayor beneficio: {mejor_producto}")
    if beneficio_total > 0:
        print(f"Peso sobre el beneficio: {peso_producto:.2f} %")

    ruta_excel = archivo.with_name("Informe_Comercial_2025.xlsx")

    with pd.ExcelWriter(ruta_excel, engine="openpyxl") as writer:

        # EXPORTAR LAS CINCO HOJAS

        df.to_excel(writer, sheet_name="Datos", index=False)

        resumen_comercial.to_excel(
            writer, sheet_name="Comerciales"
        )

        resumen_mensual.to_excel(
            writer, sheet_name="Evolución mensual"
        )

        ventas_altas.to_excel(
            writer, sheet_name="Grandes ventas", index=False
        )

        ventas_perdidas.to_excel(
            writer, sheet_name="Pérdidas", index=False
        )

        # RECORRER TODAS LAS HOJAS

        for hoja in writer.book.worksheets:

            # FORMATO DE LOS ENCABEZADOS

            for celda in hoja[1]:

                nombre = str(celda.value).replace("_", " ").capitalize()
                nombre = nombre.replace("Facturacion", "Facturación")
                nombre = nombre.replace("operacion", "operación")
                celda.value = nombre

                celda.font = Font(bold=True, color="FFFFFF")

                celda.fill = PatternFill(
                    start_color="17365D",
                    fill_type="solid"
                )

                celda.alignment = Alignment(horizontal="center")

            # INMOVILIZAR ENCABEZADOS Y AÑADIR FILTROS

            hoja.freeze_panes = "A2"
            hoja.auto_filter.ref = hoja.dimensions

            # AJUSTAR ANCHURA DE COLUMNAS

            for columna in hoja.columns:

                longitud_maxima = max(
                    len(str(celda.value)) for celda in columna
                )

                letra = get_column_letter(columna[0].column)

                hoja.column_dimensions[letra].width = min(
                    longitud_maxima + 6, 35
                )

            # APLICAR FORMATOS NUMÉRICOS

            for columna in hoja.columns:

                encabezado = columna[0].value

                for celda in columna[1:]:

                    # FORMATO MONETARIO

                    if encabezado in (
                        "Facturación", "Coste total", "Beneficio",
                        "Beneficio bruto", "Precio unitario",
                        "Coste unitario", "Ticket medio",
                        "Beneficio por operación"
                    ):
                        celda.number_format = '#,##0.00 "€"'

                    # FORMATO PORCENTUAL

                    elif encabezado in (
                        "Margen", "Margen porcentual", "Crecimiento"
                    ):
                        if isinstance(celda.value, (int, float)):
                            celda.value /= 100
                        celda.number_format = "0.00%"

                    # FORMATO DE NÚMEROS ENTEROS

                    elif encabezado in ("Unidades", "Operaciones"):
                        celda.number_format = '#,##0'

                    # FORMATO DE FECHA

                    elif encabezado == "Fecha":
                        celda.number_format = "DD/MM/YYYY"

                    # RESALTAR VALORES NEGATIVOS EN ROJO

                    if encabezado in (
                        "Beneficio", "Beneficio bruto",
                        "Margen", "Margen porcentual", "Crecimiento"
                    ):
                        if isinstance(celda.value, (int, float)) and celda.value < 0:
                            celda.font = Font(color="C00000", bold=True)

        # CREAR HOJA DE RESUMEN EJECUTIVO

        resumen = writer.book.create_sheet("Resumen ejecutivo", 0)

        resumen.sheet_view.showGridLines = False

        # TÍTULO PRINCIPAL

        resumen.merge_cells("B2:I3")

        titulo = resumen["B2"]
        titulo.value = "INFORME EJECUTIVO DE VENTAS 2025"

        titulo.font = Font(
            bold=True, size=20, color="FFFFFF"
        )

        titulo.fill = PatternFill(
            start_color="17365D", fill_type="solid"
        )

        titulo.alignment = Alignment(
            horizontal="center", vertical="center"
        )

        # INDICADORES PRINCIPALES

        indicadores = [
            ("Facturación total", facturacion_total, '#,##0.00 "€"'),
            ("Beneficio bruto", beneficio_total, '#,##0.00 "€"'),
            ("Margen global", margen_global / 100, "0.00%"),
            ("Ticket medio", ticket_medio, '#,##0.00 "€"'),
            ("Unidades vendidas", unidades_vendidas, '#,##0'),
            ("Operaciones", len(df), '#,##0')
        ]

        for fila, (nombre, valor, formato) in enumerate(
            indicadores, start=5
        ):

            resumen[f"B{fila}"] = nombre
            resumen[f"C{fila}"] = valor

            resumen[f"B{fila}"].font = Font(
                bold=True, color="17365D", size=12
            )

            resumen[f"C{fila}"].font = Font(
                bold=True, size=12
            )

            resumen[f"C{fila}"].number_format = formato
            resumen.row_dimensions[fila].height = 25

        # AJUSTAR ANCHURA DE COLUMNAS

        resumen.column_dimensions["B"].width = 28
        resumen.column_dimensions["C"].width = 24

        for letra in "DEFGHI":
            resumen.column_dimensions[letra].width = 15

        # CONCLUSIONES EJECUTIVAS

        resumen.merge_cells("E5:I5")

        resumen["E5"] = "PRINCIPALES CONCLUSIONES"

        resumen["E5"].font = Font(
            bold=True, color="FFFFFF", size=12
        )

        resumen["E5"].fill = PatternFill(
            start_color="17365D", fill_type="solid"
        )

        resumen["E5"].alignment = Alignment(horizontal="center")

        conclusiones = [
            f"Mayor facturación: {mejor_comercial}",
            f"Mayor beneficio: {mejor_beneficio}",
            f"Mayor margen: {mejor_margen}",
            f"Mejor mes de ventas: {mejor_mes}",
            f"Mayor beneficio bruto: {mejor_producto}" + (f" ({peso_producto:.2f} %)".replace(".", ",") if beneficio_total > 0 else "")
        ]

        for fila, texto in enumerate(conclusiones, start=6):

            resumen.merge_cells(f"E{fila}:I{fila}")

            resumen[f"E{fila}"] = texto

            resumen[f"E{fila}"].font = Font(
                size=11, color="17365D"
            )

            resumen[f"E{fila}"].alignment = Alignment(
                vertical="center"
            )

        # INSERTAR GRÁFICOS

        graficos = [
            ("evolucion_ventas.png", "B12"),
            ("facturacion_comercial.png", "B42"),
            ("beneficio_comercial.png", "B68")
        ]

        for nombre_imagen, posicion in graficos:

            imagen = Image(archivo.with_name(nombre_imagen))
            imagen.width = 1000
            imagen.height = 500

            resumen.add_image(imagen, posicion)

        writer.book.active = 0
    print("Informe Excel generado correctamente.")
    plt.close("all")


if __name__ == "__main__":
    main()
