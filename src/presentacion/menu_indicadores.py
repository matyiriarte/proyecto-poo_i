from servicios import indicadores


def ver_uf(usuario):
    indicador = indicadores.consultar_indicador(usuario, "uf")
    print(f"{indicador} (dato guardado)")


def actualizar_uf(usuario):
    indicador, origen = indicadores.actualizar_indicador(usuario, "uf")
    if origen == "api":
        print(f"{indicador} (actualizado desde la API)")
    else:
        print("La API no respondió. Se muestra el último dato guardado:")
        print(f"{indicador} (respaldo local)")