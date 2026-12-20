import os
import unittest

from unittest.mock import patch

from app.main import (
    estado_por_tiempo,
    obtener_estado_aplicacion,
    obtener_limite_pedidos
)


class PruebasEstado(unittest.TestCase):

    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_supera_limite_aceptable(self):
        self.assertEqual(
            estado_por_tiempo(501),
            "revisar"
        )


class PruebasMantenimiento(unittest.TestCase):

    def test_mantenimiento_activado(self):

        with patch.dict(
            os.environ,
            {"MAINTENANCE_MODE": "true"}
        ):
            codigo, estado = obtener_estado_aplicacion()

            self.assertEqual(codigo, 503)
            self.assertEqual(estado, "mantenimiento")

    def test_mantenimiento_desactivado(self):

        with patch.dict(
            os.environ,
            {"MAINTENANCE_MODE": "false"}
        ):
            codigo, estado = obtener_estado_aplicacion()

            self.assertEqual(codigo, 200)
            self.assertEqual(estado, "activo")

    def test_mantenimiento_no_definido(self):

        with patch.dict(os.environ, {}, clear=True):

            codigo, estado = obtener_estado_aplicacion()

            self.assertEqual(codigo, 200)
            self.assertEqual(estado, "activo")

class PruebasLimitePedidos(unittest.TestCase):

    def test_limite_predeterminado(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(obtener_limite_pedidos(), 20)

    def test_limite_configurado(self):
        with patch.dict(
            os.environ,
            {"LIMITE_PEDIDOS": "5"}
        ):
            self.assertEqual(obtener_limite_pedidos(), 5)

    def test_limite_personalizado(self):
        with patch.dict(
            os.environ,
            {"LIMITE_PEDIDOS": "25"}
        ):
            self.assertEqual(obtener_limite_pedidos(), 25)

    def test_limite_invalido(self):
        with patch.dict(
            os.environ,
            {"LIMITE_PEDIDOS": "0"}
        ):
            with self.assertRaises(ValueError):
                obtener_limite_pedidos()
                
if __name__ == "__main__":
    unittest.main()
