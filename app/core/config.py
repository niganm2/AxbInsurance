from pathlib import Path

from pydantic import Field, computed_field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

# 以当前文件为基准，找向上2级的父目录，也就是项目的根目录
APP_ROOT = Path(__file__).resolve().parents[2]


# 公共settings，配置.env文件位置
class EnvSettings(BaseSettings):  # 继承BaseSettings
    model_config = SettingsConfigDict(
        env_file=(APP_ROOT / ".env",),
        env_file_encoding="utf-8",
        extra="ignore",  # settings中未定义的字段被忽略
    )


# 应用配置
class AppSettings(EnvSettings):
    name: str = Field(alias="APP_NAME")
    host: str = Field(alias="APP_HOST", default="127.0.0.1")
    port: int = Field(alias="APP_PORT", default=8001)
    debug: bool = Field(alias="APP_DEBUG", default=True, description="是否开启FastAPI的DEBUG模式")


# 数据库配置
class DatabaseSettings(EnvSettings):
    scheme: str = Field(alias="DB_SCHEME", default="postgresql+asyncpg",
                        description="方言+驱动，如 postgresql+asyncpg / postgresql+psycopg")
    host: str = Field(alias="DB_HOST", default="localhost")
    port: int = Field(alias="DB_PORT", default=5432)
    name: str = Field(alias="DB_NAME", default="insurance")
    user: str = Field(alias="DB_USER", default="insurance")
    password: str = Field(alias="DB_PASSWORD", default="insurance123")
    echo: bool = Field(alias="DB_ECHO", default=False)
    pool_size: int = Field(alias="DB_POOL_SIZE", default=5)
    max_overflow: int = Field(alias="DB_MAX_OVERFLOW", default=10)
    pool_recycle: int = Field(alias="DB_POOL_RECYCLE", default=1800)

    def build_url(self, scheme: str):
        return PostgresDsn.build(
            scheme=scheme,
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            path=self.name,
        ).encoded_string()

    @computed_field
    @property
    def url(self) -> str:
        # 自动拼接URL路径
        return self.build_url("postgresql+asyncpg")


    @computed_field
    @property
    def checkpoint_url(self) -> str:
        # checkpointer 用 psycopg 驱动，DSN 不带 +asyncpg 后缀
        return self.build_url("postgresql")


# 模型配置
class LLMSettings(EnvSettings):
    api_key: str = Field(alias="DASHSCOPE_API_KEY")
    base_url: str = Field(alias="DASHSCOPE_BASE_URL", default="https://dashscope.aliyuncs.com/compatible-mode/v1")
    chat_model: str = Field(alias="CHAT_MODEL", default="qwen-plus")


# 日志配置
class LoggingSettings(EnvSettings):
    level: str = Field(alias="LOGGING_LEVEL", default="INFO")  # 可选值：DEBUG、INFO、WARNING、ERROR、CRITICAL


class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


# 项目启动直接初始化
settings = Settings()
