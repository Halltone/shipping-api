from domain.models import Envio
from application.ports.outbound import RepositorioEnvios
from adapters.outbound.postgres.database import DatabaseConnection


class RepositorioPostgres(RepositorioEnvios):
    def __init__(self):
        self.db = DatabaseConnection()

    def inicializar_esquema(self) -> None:
        create_query = """
        CREATE TABLE IF NOT EXISTS envios (
            id SERIAL PRIMARY KEY,
            peso FLOAT NOT NULL,
            tipo_de_envio VARCHAR(50) NOT NULL,
            costo_total NUMERIC(12, 2) NOT NULL
        );
        """
        type_query = """
        SELECT data_type
        FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'envios'
          AND column_name = 'costo_total';
        """
        invalid_rows_query = """
        SELECT id, peso, tipo_de_envio, costo_total
        FROM envios
        WHERE costo_total = 'NaN'::float8
           OR costo_total = 'Infinity'::float8
           OR costo_total = '-Infinity'::float8
           OR costo_total <= 0
           OR costo_total >= 10000000000;
        """
        migrate_query = """
        ALTER TABLE envios
        ALTER COLUMN costo_total TYPE NUMERIC(12, 2)
        USING ROUND(costo_total::numeric, 2);
        """
        with self.db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(create_query)
                cur.execute(type_query)
                col_type = cur.fetchone()
                if col_type and col_type[0] in ("double precision", "real"):
                    cur.execute(invalid_rows_query)
                    filas_invalidas = cur.fetchall()
                    if filas_invalidas:
                        raise RuntimeError(
                            "Migración abortada: se detectaron filas con costo_total inválido "
                            f"(NaN, infinito o fuera de rango) y no fueron borradas: {filas_invalidas}"
                        )
                    cur.execute(migrate_query)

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
            Envio.reconstruir(id=fila[0], peso=fila[1], tipo_de_envio=fila[2], costo_total=fila[3])
            for fila in filas
        ]
