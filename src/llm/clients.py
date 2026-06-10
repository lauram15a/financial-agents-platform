"""
Centralized Azure client factory with Managed Identity support.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import sys
from dataclasses import dataclass
from typing import Optional

from azure.identity import (
    DefaultAzureCredential,
    ManagedIdentityCredential,
    get_bearer_token_provider,
)
from openai import AzureOpenAI, OpenAI

try:
    from services.AiSearch import get_ai_search  # type: ignore
except Exception:
    get_ai_search = None

try:
    from services.BlobStorage import get_blob_storage  # type: ignore
except Exception:
    get_blob_storage = None


logger = logging.getLogger(__name__)

if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    )
    logger.addHandler(_handler)

logger.setLevel(logging.INFO)
logger.propagate = False

logger.info("[AUTH] Inicializando cliente central de Azure (clients.py cargado)")


MANAGED_IDENTITY_CLIENT_ID = os.getenv("MANAGED_IDENTITY_CLIENT_ID", "").strip()


@dataclass
class ClientsConfig:
    """Centralized configuration that mirrors .env variables."""

    azure_openai_endpoint: str = ""
    azure_openai_deployment: str = ""
    azure_openai_api_version: str = ""

    azure_docint_endpoint: str = ""

    azure_search_endpoint: str = ""
    azure_search_index_name: str = ""

    azure_openai_embedding_endpoint: str = ""
    azure_openai_embedding_deployment: str = ""
    azure_openai_embedding_api_version: str = ""

    azure_openai_gpt52_endpoint: str = ""
    azure_openai_gpt52_deployment: str = ""
    azure_openai_gpt52_api_version: str = ""

    azure_openai_o3dr_endpoint: str = ""
    azure_openai_o3dr_deployment: str = ""
    azure_openai_o3dr_api_version: str = ""

    azure_client_id: str = ""

    azure_storage_blob_account_url: str = ""
    azure_openai_timeout_s: float = 60.0

    @classmethod
    def from_env(cls) -> "ClientsConfig":
        logger.info("[CONFIG] Cargando configuración desde variables de entorno")

        return cls(
            azure_openai_endpoint=(os.getenv("AZURE_OPENAI_ENDPOINT") or "").strip(),
            azure_openai_deployment=(os.getenv("AZURE_OPENAI_DEPLOYMENT") or "").strip(),
            azure_openai_api_version=(os.getenv("AZURE_OPENAI_API_VERSION") or "").strip(),
            azure_docint_endpoint=(os.getenv("AZURE_DOCINT_ENDPOINT") or "").strip().strip("'\""),
            azure_search_endpoint=(os.getenv("AZURE_SEARCH_ENDPOINT") or "").strip(),
            azure_search_index_name=(os.getenv("AZURE_SEARCH_INDEX_NAME") or "").strip(),
            azure_openai_embedding_endpoint=(os.getenv("AZURE_OPENAI_EMBEDDING_ENDPOINT") or "").strip(),
            azure_openai_embedding_deployment=(os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT") or "").strip(),
            azure_openai_embedding_api_version=(os.getenv("AZURE_OPENAI_EMBEDDING_API_VERSION") or "").strip(),
            azure_openai_gpt52_endpoint=(os.getenv("AZURE_OPENAI_GPT52_ENDPOINT") or "").strip(),
            azure_openai_gpt52_deployment=(os.getenv("AZURE_OPENAI_GPT52_DEPLOYMENT") or "").strip(),
            azure_openai_gpt52_api_version=(os.getenv("AZURE_OPENAI_GPT52_API_VERSION") or "").strip(),
            azure_openai_o3dr_endpoint=(
                os.getenv("AZURE_OPENAI_DEEP_RESEARCH_ENDPOINT")
                or os.getenv("AZURE_OPENAI_O3DR_ENDPOINT")
                or ""
            ).strip(),
            azure_openai_o3dr_deployment=(
                os.getenv("AZURE_OPENAI_DEEP_RESEARCH_DEPLOYMENT")
                or os.getenv("AZURE_OPENAI_O3DR_DEPLOYMENT")
                or ""
            ).strip(),
            azure_openai_o3dr_api_version=(
                os.getenv("AZURE_OPENAI_DEEP_RESEARCH_API_VERSION")
                or os.getenv("AZURE_OPENAI_O3DR_API_VERSION")
                or ""
            ).strip(),
            azure_client_id=(os.getenv("AZURE_CLIENT_ID") or MANAGED_IDENTITY_CLIENT_ID).strip(),
            azure_storage_blob_account_url=(os.getenv("AZURE_STORAGE_BLOB_ACCOUNT_URL") or "").strip(),
            azure_openai_timeout_s=float(os.getenv("AZURE_OPENAI_TIMEOUT_S") or "60"),
        )


class Clients:
    """Central Azure client manager."""

    COGNITIVE_SCOPE = "https://cognitiveservices.azure.com/.default"

    _AZURE_HOST_IDENTITY_HINTS = (
        "IDENTITY_ENDPOINT",
        "MSI_ENDPOINT",
        "WEBSITE_INSTANCE_ID",
        "CONTAINER_APP_NAME",
        "FUNCTIONS_EXTENSION_VERSION",
    )

    def __init__(
        self,
        AZURE_SEARCH_ENDPOINT: str = "",
        AZURE_OPENAI_ENDPOINT: str = "",
        AZURE_OPENAI_API_VERSION: str = "",
        AZURE_DOC_INT_ENDPOINT: str = "",
        *,
        config: Optional[ClientsConfig] = None,
    ) -> None:

        logger.info("[CLIENTS] Inicializando clase Clients")

        if config is None:
            logger.info("[CLIENTS] Usando configuración parcial por parámetros")
            config = ClientsConfig(
                azure_search_endpoint=AZURE_SEARCH_ENDPOINT,
                azure_openai_endpoint=AZURE_OPENAI_ENDPOINT,
                azure_openai_api_version=AZURE_OPENAI_API_VERSION,
                azure_docint_endpoint=AZURE_DOC_INT_ENDPOINT,
            )

        self.config = config

        self.AZURE_SEARCH_ENDPOINT = self.config.azure_search_endpoint
        self.AZURE_OPENAI_ENDPOINT = (
            self.config.azure_openai_gpt52_endpoint or self.config.azure_openai_endpoint
        )
        self.AZURE_OPENAI_API_VERSION = (
            self.config.azure_openai_gpt52_api_version or self.config.azure_openai_api_version
        )
        self.AZURE_DOC_INT_ENDPOINT = self.config.azure_docint_endpoint

        self._credential = None
        self._token_provider = None

        logger.info("[CLIENTS] Configuración cargada correctamente")

    @classmethod
    def from_env(cls) -> "Clients":
        logger.info("[CLIENTS] from_env() llamado")
        return cls(config=ClientsConfig.from_env())

    @classmethod
    def from_config(cls, config: ClientsConfig) -> "Clients":
        logger.info("[CLIENTS] from_config() llamado")
        return cls(config=config)

    def _is_running_in_azure_host(self) -> bool:
        detected = any((os.getenv(k) or "").strip() for k in self._AZURE_HOST_IDENTITY_HINTS)
        logger.info("[AUTH] Entorno Azure detectado: %s", detected)
        return detected

    def _log_credential_identity(self, credential) -> None:
        try:
            token = credential.get_token("https://management.azure.com/.default")
            payload_b64 = token.token.split(".")[1]
            payload_b64 += "=" * (4 - len(payload_b64) % 4)
            claims = json.loads(base64.urlsafe_b64decode(payload_b64))

            identity = (
                claims.get("upn")
                or claims.get("unique_name")
                or claims.get("appid")
                or claims.get("oid")
                or "unknown"
            )

            logger.info(
                "[AUTH] Identidad autenticada: %s (oid=%s, tid=%s)",
                identity,
                claims.get("oid"),
                claims.get("tid"),
            )

        except Exception as exc:
            logger.warning("[AUTH] No se pudo resolver identidad: %s", exc)

    def _ensure_az_cli_on_path(self) -> None:
        import shutil

        if shutil.which("az") or shutil.which("az.cmd"):
            logger.info("[AUTH] Azure CLI ya disponible en PATH")
            return

        logger.info("[AUTH] Azure CLI no detectado en PATH, intentando añadirlo")

        current_path = os.environ.get("PATH", "")
        candidates = [
            r"C:\Tools\azure-cli-2.86.0-x64\bin",
            r"C:\Program Files (x86)\Microsoft SDKs\Azure\CLI2\wbin",
            r"C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin",
        ]

        for candidate in candidates:
            if os.path.isdir(candidate) and candidate not in current_path:
                os.environ["PATH"] = candidate + os.pathsep + current_path
                logger.info("[AUTH] Azure CLI añadido a PATH: %s", candidate)
                return

    def _build_credential(self):
        logger.info("[AUTH] Construyendo credencial Azure")

        client_id = (self.config.azure_client_id or "").strip() or None
        in_azure = self._is_running_in_azure_host()

        if in_azure:
            logger.info("[AUTH] Modo Azure host activo")

            if client_id:
                logger.info("[AUTH] Usando ManagedIdentityCredential (user-assigned)")
                credential = ManagedIdentityCredential(client_id=client_id)
            else:
                logger.info("[AUTH] Usando ManagedIdentityCredential (system-assigned)")
                credential = ManagedIdentityCredential()

        else:
            self._ensure_az_cli_on_path()
            logger.info("[AUTH] Modo local: DefaultAzureCredential (sin MI)")
            credential = DefaultAzureCredential(exclude_managed_identity_credential=True)

        self._log_credential_identity(credential)
        return credential

    def _get_credential(self):
        if self._credential is None:
            logger.info("[AUTH] Creando credencial (lazy init)")
            self._credential = self._build_credential()
        return self._credential

    def _get_cognitive_token_provider(self):
        if self._token_provider is None:
            logger.info("[AUTH] Creando token provider")
            self._token_provider = get_bearer_token_provider(
                self._get_credential(),
                self.COGNITIVE_SCOPE,
            )
        return self._token_provider

    def get_oai_client(self, max_retries: int = 6) -> AzureOpenAI:
        logger.info("[AZURE-OPENAI] Creando cliente chat/completions")

        if not self.AZURE_OPENAI_ENDPOINT or not self.AZURE_OPENAI_API_VERSION:
            raise ValueError("OpenAI endpoint/api_version no configurado")

        return AzureOpenAI(
            azure_ad_token_provider=self._get_cognitive_token_provider(),
            api_version=self.AZURE_OPENAI_API_VERSION,
            azure_endpoint=self.AZURE_OPENAI_ENDPOINT,
            max_retries=max_retries,
        )

    def get_embedding_oai_client(self, max_retries: int = 6) -> AzureOpenAI:
        logger.info("[AZURE-OPENAI] Creando cliente embeddings")

        endpoint = (
            self.config.azure_openai_embedding_endpoint
            or self.config.azure_openai_gpt52_endpoint
            or self.config.azure_openai_endpoint
        )

        api_version = (
            self.config.azure_openai_embedding_api_version
            or self.config.azure_openai_gpt52_api_version
            or self.config.azure_openai_api_version
        )

        return AzureOpenAI(
            azure_ad_token_provider=self._get_cognitive_token_provider(),
            api_version=api_version,
            azure_endpoint=endpoint,
            max_retries=max_retries,
        )

    def get_docint_client(self):
        logger.info("[DOCINT] Creando cliente Document Intelligence")

        from azure.ai.documentintelligence import DocumentIntelligenceClient

        return DocumentIntelligenceClient(
            endpoint=self.AZURE_DOC_INT_ENDPOINT,
            credential=self._get_credential(),
        )

    def get_search_client(self, index_name: str):
        logger.info("[SEARCH] Creando SearchClient para índice: %s", index_name)

        if get_ai_search is not None:
            return get_ai_search(endpoint=self.AZURE_SEARCH_ENDPOINT).get_search_client(index_name)

        from azure.search.documents import SearchClient

        return SearchClient(
            endpoint=self.AZURE_SEARCH_ENDPOINT,
            index_name=index_name,
            credential=self._get_credential(),
        )

    def get_index_client(self):
        logger.info("[SEARCH] Creando IndexClient")

        from azure.search.documents.indexes import SearchIndexClient

        return SearchIndexClient(
            endpoint=self.AZURE_SEARCH_ENDPOINT,
            credential=self._get_credential(),
        )

    def get_blob_service_client(self):
        logger.info("[BLOB] Creando BlobServiceClient")

        from azure.storage.blob import BlobServiceClient

        return BlobServiceClient(
            account_url=self.config.azure_storage_blob_account_url,
            credential=self._get_credential(),
        )

    def get_deep_research_oai_client(self, max_retries: int = 3) -> tuple[OpenAI, str]:
        logger.info("[DEEP-RESEARCH] Creando cliente OpenAI dedicado")

        endpoint, deployment, _ = (
            self.config.azure_openai_o3dr_endpoint,
            self.config.azure_openai_o3dr_deployment,
            self.config.azure_openai_o3dr_api_version,
        )

        token = self._get_credential().get_token(self.COGNITIVE_SCOPE)

        client = OpenAI(
            base_url=endpoint,
            api_key=token.token,
            max_retries=max_retries,
        )

        logger.info("[DEEP-RESEARCH] Cliente listo")
        return client, deployment
    
    def get_gpt_deployment(self) -> str:
        logger.info("[AZURE-OPENAI] Resolviendo deployment GPT")

        return (
            self.config.azure_openai_gpt52_deployment
            or self.config.azure_openai_deployment
        )