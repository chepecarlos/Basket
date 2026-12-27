import os
import shutil

import basket.miLibrerias as miLibrerias
from typing import Optional


logger = miLibrerias.ConfigurarLogging(__name__)


def _obtenerPlantilla(archivo, atributo, **opciones):
    try:
        ruta = miLibrerias.ObtenerValor(archivo, atributo, **opciones)
    except (OSError, KeyError) as err:
        logger.error(f"No se pudo leer {archivo}[{atributo}]: {err}")
        raise SystemExit(1) from None

    if not isinstance(ruta, (str, os.PathLike)) or not str(ruta).strip():
        logger.error(f"Configura una ruta de plantilla en {archivo}[{atributo}]")
        raise SystemExit(1)
    return ruta


def CrearFolderVideo(nombreFolder: str, folder: Optional[str] = None) -> None:
    """Copia Folder Base de proyectos a directorio actual.

    Args:
        NombreFolder (str): Nombre del nuevo folder.
        Folder (str, optional): Directorio donde se creara el nuevo folder.
            Si no se especifica, se usa el directorio actual.
            Defaults to None.
    """
    archivo: str = "data/plantilla"
    atributo: str = "proyecto_ejemplo"
    nombreFolder: str = NombreSinEspacios(nombreFolder)
    folderBase = _obtenerPlantilla(archivo, atributo, depuracion=True)
    if not os.path.isdir(folderBase):
        logger.error(f"No se encontró el directorio de plantilla en {archivo}[{atributo}]: {folderBase}")
        raise SystemExit(1)

    if folder is None:
        folder = os.getcwd()
    nuevoFolder = os.path.join(folder, nombreFolder)

    try:
        shutil.copytree(folderBase, nuevoFolder)
    except OSError as err:
        logger.error(f"No se pudo copiar la plantilla de {folderBase} a {nuevoFolder}: {err}")
        raise SystemExit(1) from None

    logger.info("Folder Creado")
    crearPaginaNotion(nuevoFolder)
    actualizarEstadoNotion(nuevoFolder)


def crearPaginaNotion(nuevoFolder: str) -> None:
    """Crear pagina en Notion para el nuevo proyecto."""
    from tooltube.minotion.minotion import crearNotion

    crearNotion(nuevoFolder)


def actualizarEstadoNotion(nuevoFolder: str) -> None:
    """Actualizar estado en Notion del nuevo proyecto."""
    from tooltube.tooltube_analisis import actualizarEstado

    actualizarEstado(nuevoFolder)


def CrearArticulo(NombreArticulo):
    """Copia Articulo Base a directorio actual."""
    archivo = "data/plantilla.json"
    atributo = "articulo_base"
    NombreArticulo = NombreSinEspacios(NombreArticulo)
    ArticuloBase = _obtenerPlantilla(archivo, atributo)
    if not os.path.isfile(ArticuloBase):
        logger.error(f"No se encontró el archivo de plantilla en {archivo}[{atributo}]: {ArticuloBase}")
        raise SystemExit(1)

    NuevoArticulo = os.path.join(os.getcwd(), NombreArticulo + ".md")
    try:
        shutil.copy2(ArticuloBase, NuevoArticulo)
    except OSError as err:
        logger.error(f"No se pudo copiar la plantilla de {ArticuloBase} a {NuevoArticulo}: {err}")
        raise SystemExit(1) from None
    logger.info("Articulo Creado")


def NombreSinEspacios(Nombre: str) -> str:
    """Remplaza espacios en blanco por guiones bajos.

    Args:
        Nombre (str): Nombre a procesar.
    Raises:
        ValueError: Si el nombre es None.
    Returns:
        str: Nombre sin espacios.
    """
    if Nombre is not None:
        return Nombre.replace(" ", "_")
    raise ValueError("El nombre no puede ser None")
