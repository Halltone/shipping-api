from domain.models import Envio
from application.ports.outbound import RepositorioEnvios
from adapters.outbound.postgres.database import DatabaseConnection


class RepositorioPostgres(RepositorioEnvios):
    def __init__(self):
        self.db = DatabaseConnection()
        self._crear_tabla()

    def _crear_tabla(self):
        query = """
        CREATE TABLE IF NOT EXISTS envios (
            id SERIAL PRIMARY KEY,
            peso FLOAT NOT NULL,
            tipo_de_envio VARCHAR(50) NOT NULL,
            costo_total FLOAT NOT NULL
        );
        """
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)

    def guardar(self, envio: Envio) -> Envio:
        query = """
        INSERT INTO envios (peso, tipo_de_envio, costo_total)
        VALUES (%s, %s, %s)
        RETURNING id;
        """
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (envio.peso, envio.tipo_de_envio, envio.costo_total))
                fila = cur.fetchone()
                if fila:
                    envio.id = fila[0]
        return envio

    def listar_todos(self) -> list[Envio]:
        query = "SELECT id, peso, tipo_de_envio, costo_total FROM envios;"
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                filas = cur.fetchall()
        return [
            Envio(id=fila[0], peso=fila[1], tipo_de_envio=fila[2], costo_total=fila[3])
            for fila in filas
        ]