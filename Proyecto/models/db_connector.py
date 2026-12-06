"""PostgreSQL connection pool and transaction helpers for the e-commerce app."""

import os
from contextlib import contextmanager
from pathlib import Path
from threading import RLock
from typing import Any, Iterator, Optional, Sequence

import psycopg2
from dotenv import load_dotenv
from psycopg2 import pool

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)


class DatabaseConnector:
    """Administra el pool seguro por hilos y confirma o revierte cada transacción."""

    _pool: Optional[pool.ThreadedConnectionPool] = None
    _pool_lock = RLock()

    @classmethod
    def _positive_int(cls, key: str, default: int) -> int:
        """Lee una variable entera del entorno y valida que sea mayor que cero."""
        raw_value = os.getenv(key, str(default))
        try:
            value = int(raw_value)
        except ValueError as exc:
            raise RuntimeError(f"{key} debe ser un numero entero.") from exc
        if value < 1:
            raise RuntimeError(f"{key} debe ser mayor que cero.")
        return value

    @classmethod
    def initialize_pool(cls) -> None:
        """Inicializa una única vez el pool usando variables de entorno o el archivo .env."""
        with cls._pool_lock:
            if cls._pool is not None:
                return

            required = ("DB_NAME", "DB_USER", "DB_PASSWORD")
            missing = [key for key in required if not os.getenv(key)]
            if missing:
                raise RuntimeError(
                    f"Faltan variables de entorno requeridas: {', '.join(missing)}"
                )

            min_connections = cls._positive_int("DB_POOL_MIN", 1)
            max_connections = cls._positive_int("DB_POOL_MAX", 5)
            if max_connections < min_connections:
                raise RuntimeError("DB_POOL_MAX no puede ser menor que DB_POOL_MIN.")

            connect_timeout = cls._positive_int("DB_CONNECT_TIMEOUT", 5)
            connection_options = {
                "host": os.getenv("DB_HOST", "localhost"),
                "port": cls._positive_int("DB_PORT", 5432),
                "dbname": os.environ["DB_NAME"],
                "user": os.environ["DB_USER"],
                "password": os.environ["DB_PASSWORD"],
                "connect_timeout": connect_timeout,
                "application_name": "ecommerce-app",
                "sslmode": os.getenv("DB_SSLMODE", "prefer"),
            }
            cls._pool = pool.ThreadedConnectionPool(
                min_connections,
                max_connections,
                **connection_options,
            )

    @classmethod
    @contextmanager
    def connection(cls) -> Iterator[Any]:
        """Entrega una conexión y trata el conjunto de operaciones como una transacción."""
        cls.initialize_pool()
        with cls._pool_lock:
            connection_pool = cls._pool
        if connection_pool is None:
            raise RuntimeError("El pool de PostgreSQL no esta inicializado.")

        connection = connection_pool.getconn()
        discard_connection = False
        try:
            yield connection
            connection.commit()
        except Exception:
            try:
                connection.rollback()
            except psycopg2.Error:
                discard_connection = True
            raise
        finally:
            try:
                connection_pool.putconn(
                    connection,
                    close=discard_connection or bool(connection.closed),
                )
            except psycopg2.Error:
                connection.close()

    @classmethod
    def execute(
        cls,
        query: str,
        params: Optional[Sequence[Any]] = None,
        fetch: bool = False,
    ) -> Optional[list[tuple[Any, ...]]]:
        """Ejecuta SQL parametrizado y devuelve todas las filas si se solicita."""
        with cls.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params)
                if fetch:
                    return cursor.fetchall() if cursor.description is not None else []
                return None

    @classmethod
    def healthcheck(cls) -> dict[str, str]:
        """Devuelve metadatos básicos sin exponer las credenciales de acceso."""
        with cls.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT current_database(),
                           current_user,
                           current_setting('server_version');
                    """
                )
                database, user, version = cursor.fetchone()
        return {"database": database, "user": user, "server_version": version}

    @classmethod
    def close_pool(cls) -> None:
        """Cierra todas las conexiones del pool al finalizar la aplicación."""
        with cls._pool_lock:
            if cls._pool is not None:
                cls._pool.closeall()
                cls._pool = None

