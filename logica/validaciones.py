def validar_nombre(nombre):

    nombre = " ".join(nombre.split())

    if not nombre:
        return False, "El nombre no puede estar vacío."

    if not nombre.replace(" ", "").isalpha():
        return False, "Solo se permiten letras y espacios."

    return True, ""