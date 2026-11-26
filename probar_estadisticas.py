import os
from database import SessionLocal
from crud.estadistica_crud import (
    ingredientes_mas_usados,
    menus_mas_comprados,
    resumen_general,
    ventas_por_periodo,)
from seed import sembrar

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False


def probar_estadisticas():
    # Asegura datos de ejemplo si la BD está vacía
    sembrar()

    with SessionLocal() as db:
        resumen = resumen_general(db)
        print("\n=== RESUMEN GENERAL ===")
        print(resumen)

        periodos = ["diario", "semanal", "mensual", "anual"]
        for periodo in periodos:
            etiquetas, valores = ventas_por_periodo(db, periodo)
            print(f"\n--- Ventas ({periodo}) ---")
            for etq, val in zip(etiquetas, valores):
                if val > 0:
                    print(f"  {etq}: ${val:,.0f}")

        menus_etq, menus_val = menus_mas_comprados(db)
        print("\n--- Menús más comprados ---")
        for etq, val in zip(menus_etq, menus_val):
            print(f"  {etq}: {val} und.")

        ing_etq, ing_val = ingredientes_mas_usados(db)
        print("\n--- Ingredientes más usados ---")
        for etq, val in zip(ing_etq, ing_val):
            print(f"  {etq}: {val}")

        if MATPLOTLIB_OK:
            os.makedirs("salida_graficos", exist_ok=True)
            for periodo in periodos:
                etq, val = ventas_por_periodo(db, periodo)
                fig, ax = plt.subplots(figsize=(7, 4))
                ax.bar(etq, val)
                ax.set_title(f"Ventas - {periodo}")
                plt.xticks(rotation=45, ha="right")
                fig.tight_layout()
                fig.savefig(f"salida_graficos/ventas_{periodo}.png", dpi=120)
                plt.close(fig)

            fig, ax = plt.subplots(figsize=(7, 4))
            ax.barh(menus_etq, menus_val)
            ax.set_title("Menús más comprados")
            fig.tight_layout()
            fig.savefig("salida_graficos/menus_mas_comprados.png", dpi=120)
            plt.close(fig)

            fig, ax = plt.subplots(figsize=(7, 4))
            ax.bar(ing_etq, ing_val)
            ax.set_title("Ingredientes más usados")
            plt.xticks(rotation=45, ha="right")
            fig.tight_layout()
            fig.savefig("salida_graficos/ingredientes_mas_usados.png", dpi=120)
            plt.close(fig)

            print("\nGráficos de prueba guardados en 'salida_graficos/'.")


if __name__ == "__main__":
    probar_estadisticas()
