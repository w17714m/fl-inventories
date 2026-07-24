"""Application settings loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for paths, auth, CORS, and upload limits.

    Values can be overridden with environment variables or a ``.env`` file.
    """

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    app_title: str = 'Inventory API Demo Flask'
    app_version: str = '1.0.0'
    api_key: str = 'demo-secret'
    session_cookie_name: str = 'session_id'
    max_upload_bytes: int = 2 * 1024 * 1024
    allowed_image_extensions: tuple[str, ...] = ('.png', '.jpg', '.jpeg', '.webp')

    cors_origins: list[str] = [
        'http://127.0.0.1:5000',
        'http://localhost:5000',
        'http://127.0.0.1:5500',
        'http://localhost:5500',
        'http://127.0.0.1:3000',
        'http://localhost:3000',
    ]
    cors_methods: list[str] = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']
    cors_allow_headers: list[str] = [
        'Content-Type',
        'X-API-Key',
        'Authorization',
    ]
    cors_expose_headers: list[str] = [
        'X-Session-Seen',
        'X-Inventory-Health',
    ]
    cors_supports_credentials: bool = True

    src_dir: Path = Path(__file__).resolve().parents[1]
    server_root: Path = Path(__file__).resolve().parents[2]
    web_dir: Path = server_root / 'web'
    data_dir: Path = server_root / 'data'
    static_dir: Path = web_dir / 'static'
    templates_dir: Path = web_dir / 'templates'
    uploads_dir: Path = static_dir / 'uploads'
    exports_dir: Path = static_dir / 'exports'
    logs_dir: Path = server_root / 'logs'
    db_path: Path = data_dir / 'inventory.db'

    @property
    def database_url(self) -> str:
        """Build the SQLAlchemy SQLite database URL.

        Returns:
            str: SQLAlchemy connection string for SQLite.
        """
        return f'sqlite:///{self.db_path.as_posix()}'


settings = Settings()
