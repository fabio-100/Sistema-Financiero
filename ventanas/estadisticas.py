
import customtkinter as ctk
import ctypes
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def aplicar_tema_barra(ventana):
    if ctk.get_appearance_mode() == "Dark":
        try:
            ventana.update_idletasks()

            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            valor = ctypes.c_int(1)

            hwnd = ctypes.windll.user32.GetParent(ventana.winfo_id())

            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd,
                DWMWA_USE_IMMERSIVE_DARK_MODE,
                ctypes.byref(valor),
                ctypes.sizeof(valor)
            )

        except Exception as error:
            print("Error al cambiar la barra:", error)

def abrir_estadisticas(ventana, gestor):

    # Detectar el tema seleccionado
    oscuro = ctk.get_appearance_mode() == "Dark"

    fondo = ("#F4F7FC", "#171720")
    tarjeta_fondo = ("#FFFFFF", "#202022")
    color_texto = ("#243B64", "#67678F")
    color_grafico = ("#FFFFFF", "#101014")
    color_borde = ("#DCE5F2", "#101014")

    # Colores individuales para Matplotlib
    fondo_grafico = color_grafico[1] if oscuro else color_grafico[0]
    texto_grafico = color_texto[1] if oscuro else color_texto[0]
    borde_grafico = color_borde[1] if oscuro else color_borde[0]

    panel = ctk.CTkToplevel(ventana)
    panel.after(1, lambda: aplicar_tema_barra(panel))
    panel.title("Estadísticas financieras")

    ancho = 950
    alto = 650

    panel.update_idletasks()

    x = (panel.winfo_screenwidth() - ancho) // 2
    y = (panel.winfo_screenheight() - alto) // 2

    panel.geometry(f"{ancho}x{alto}+{x}+{y}")
    panel.configure(fg_color=fondo)
    panel.transient(ventana)
    panel.grab_set()

    ctk.CTkLabel(
        panel,
        text="ESTADÍSTICAS FINANCIERAS",
        font=("Arial", 25, "bold"),
        text_color=color_texto
    ).pack(pady=20)

    # Cálculo de ingresos y egresos
    operaciones = gestor.operaciones_registradas

    ingresos = sum(
        op["monto"] for op in operaciones
        if op["tipo"] == "Ingreso"
    )

    egresos = sum(
        op["monto"] for op in operaciones
        if op["tipo"] == "Retiro"
    )

    # Tarjetas de resumen
    tarjetas = ctk.CTkFrame(panel, fg_color="transparent")
    tarjetas.pack(pady=10)

    datos = [
        ("INGRESOS", ingresos, "#269F73"),
        ("EGRESOS", egresos, "#E75B63"),
        ("SALDO ACTUAL", gestor.saldo_actual, "#4169E1")
    ]

    for titulo, monto, color in datos:

        tarjeta = ctk.CTkFrame(
            tarjetas,
            fg_color=tarjeta_fondo,
            corner_radius=12,
            border_width=1,
            border_color=color_borde
        )
        tarjeta.pack(side="left", padx=12, ipadx=15, ipady=10)

        ctk.CTkLabel(
            tarjeta,
            text=titulo,
            font=("Arial", 12, "bold"),
            text_color=color
        ).pack(padx=15, pady=5)

        ctk.CTkLabel(
            tarjeta,
            text=f"$ {monto:,.2f}",
            font=("Arial", 19, "bold"),
            text_color=color_texto
        ).pack(padx=15, pady=5)

    # Gráficos
    figura = Figure(figsize=(10, 4.5), dpi=100)
    figura.set_facecolor(fondo_grafico)

    # Gráfico de barras
    grafico = figura.add_subplot(121)
    grafico.set_facecolor(fondo_grafico)

    grafico.bar(
        ["Ingresos", "Egresos"],
        [ingresos, egresos],
        color=["#269F73", "#E75B63"]
    )

    grafico.set_title("Ingresos y egresos", color=texto_grafico)
    grafico.set_ylabel("Monto ($)", color=texto_grafico)
    grafico.tick_params(colors=texto_grafico)
    grafico.grid(axis="y", alpha=0.2)

    for borde in grafico.spines.values():
        borde.set_color(borde_grafico)

    # Gráfico circular por categoría
    circular = figura.add_subplot(122)
    circular.set_facecolor(fondo_grafico)

    categorias = gestor.gastos_categoria

    if categorias and sum(categorias.values()) > 0:

        circular.pie(
            list(categorias.values()),
            labels=list(categorias.keys()),
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops={"edgecolor": fondo_grafico},
            textprops={"color": texto_grafico}
        )

    else:
        circular.text(
            0.5, 0.5,
            "Todavía no hay gastos",
            ha="center",
            va="center",
            color=texto_grafico
        )

    circular.set_title("Gastos por categoría", color=texto_grafico)

    figura.tight_layout()

    canvas = FigureCanvasTkAgg(figura, master=panel)
    canvas.draw()

    canvas.get_tk_widget().configure(
        bg=fondo_grafico,
        highlightthickness=0
    )

    canvas.get_tk_widget().pack(pady=15)
