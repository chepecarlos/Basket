import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch


src = Path(__file__).resolve().parents[1] / "src"
with patch.object(sys, "path", [str(src), *sys.path]), patch.dict(sys.modules, {"basket.miLibrerias": Mock()}):
    from basket.operaciones import Pantillas


class PruebasPlantillas(unittest.TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.folder = self.raiz / "folder base"
        self.folder.mkdir()
        self.articulo = self.folder / "base.md"
        self.articulo.write_bytes(b"contenido")

        self.obtener = Pantillas.miLibrerias.ObtenerValor
        self.obtener.reset_mock(side_effect=True)
        self.notion = Mock()
        for parche in (
            patch("os.getcwd", return_value=str(self.raiz)),
            patch.object(Pantillas, "crearPaginaNotion", self.notion.crear),
            patch.object(Pantillas, "actualizarEstadoNotion", self.notion.actualizar),
        ):
            parche.start()
            self.addCleanup(parche.stop)

    def comprobarError(self, crear, mensaje):
        Pantillas.logger.error.reset_mock()
        with self.assertRaises(SystemExit) as error:
            crear("Nuevo")
        self.assertEqual(error.exception.code, 1)
        Pantillas.logger.error.assert_called_once()
        self.assertIn(mensaje, Pantillas.logger.error.call_args.args[0])
        self.assertEqual(self.notion.mock_calls, [])

    def test_plantillas_invalidas(self):
        for crear, atributo, tipoIncorrecto in (
            (Pantillas.CrearFolderVideo, "proyecto_ejemplo", self.articulo),
            (Pantillas.CrearArticulo, "articulo_base", self.folder),
        ):
            for ruta in (None, "", "  ", 1, str(self.raiz / "inexistente"), str(tipoIncorrecto)):
                with self.subTest(atributo=atributo, ruta=ruta):
                    self.obtener.return_value = ruta
                    self.comprobarError(crear, atributo)

    def test_falta_configuracion(self):
        self.obtener.side_effect = FileNotFoundError()
        self.comprobarError(Pantillas.CrearFolderVideo, "proyecto_ejemplo")

    def test_error_de_copia(self):
        for crear, ruta, copia in (
            (Pantillas.CrearFolderVideo, self.folder, "copytree"),
            (Pantillas.CrearArticulo, self.articulo, "copy2"),
        ):
            self.obtener.return_value = str(ruta)
            fallo = PermissionError("denegado")
            with self.subTest(copia=copia), patch.object(Pantillas.shutil, copia, side_effect=fallo):
                self.comprobarError(crear, "denegado")

    def test_crear_folder_video(self):
        self.obtener.return_value = str(self.folder)
        destino = self.raiz / "videos"
        Pantillas.CrearFolderVideo("Mi video", str(destino))
        self.obtener.assert_called_once_with("data/plantilla", "proyecto_ejemplo", depuracion=True)
        nuevo = destino / "Mi_video"
        self.assertEqual((nuevo / "base.md").read_bytes(), b"contenido")
        self.assertEqual(self.notion.mock_calls, [call.crear(str(nuevo)), call.actualizar(str(nuevo))])

    def test_crear_articulo(self):
        self.obtener.return_value = str(self.articulo)
        Pantillas.CrearArticulo("Mi articulo")
        self.obtener.assert_called_once_with("data/plantilla.json", "articulo_base")
        self.assertEqual((self.raiz / "Mi_articulo.md").read_bytes(), b"contenido")
        self.assertEqual(self.notion.mock_calls, [])
