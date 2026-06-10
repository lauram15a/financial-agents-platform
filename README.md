# Financial Agents Platform

## Descripción general

Este proyecto implementa una plataforma modular de orquestación de agentes de IA orientada a casos de uso financieros, como análisis de riesgos bancarios, KYC e inteligencia de mercado.

La arquitectura se basa en:
- Una fábrica centralizada de clientes Azure
- Un orquestador que enruta consultas a agentes LLM
- Azure OpenAI como motor principal de razonamiento
- Integraciones opcionales con Azure AI Search, Document Intelligence y Blob Storage

---

## Arquitectura

### 1. Punto de entrada
- `main.py`
- Ejecuta una interfaz CLI interactiva
- Recibe preguntas del usuario y las envía al orquestador

---

### 2. Capa de orquestación
- `src/orchestrator/orchestrate.py`
- Función principal: `run_agent(agent, user_input)`
- Responsabilidades:
  - Selección del agente adecuado
  - Construcción del prompt
  - Invocación del modelo LLM

---

### 3. Capa LLM
- `src/llm/llm.py`
- Función principal: `call_llm(prompt)`
- Encargada de:
  - Obtener el cliente Azure OpenAI desde la fábrica
  - Ejecutar `chat.completions.create`
  - Gestionar parámetros del modelo (deployment, temperatura, etc.)

---

### 4. Fábrica de clientes Azure
- `src/llm/clients.py`

Clase central:
- `Clients`
- `ClientsConfig`

Responsabilidades:
- Gestión de autenticación en Azure
- Selección dinámica de credenciales
- Generación de clientes para servicios Azure

---

## Servicios soportados

La fábrica de clientes permite crear conexiones a:

- Azure OpenAI (chat/completions)
- Azure OpenAI (embeddings)
- Azure AI Search
- Azure Document Intelligence
- Azure Blob Storage
- OpenAI API (Deep Research / Responses API)

---

## Modelo de autenticación

El sistema detecta automáticamente el entorno de ejecución.

### Entorno local
Se detecta cuando no existen variables típicas de Azure hosting.

Comportamiento:
- Usa `DefaultAzureCredential`
- Soporta:
  - Azure CLI (`az login`)
  - Visual Studio Code
  - Cache de credenciales compartidas
- Excluye Managed Identity

---

### Entorno Azure
Detectado mediante variables como:
- `IDENTITY_ENDPOINT`
- `MSI_ENDPOINT`
- `WEBSITE_INSTANCE_ID`
- `CONTAINER_APP_NAME`
- `FUNCTIONS_EXTENSION_VERSION`

Comportamiento:
- Usa `ManagedIdentityCredential`
- Soporta:
  - Identidad asignada por sistema
  - Identidad asignada por usuario (`AZURE_CLIENT_ID`)

---

## Decisiones de diseño

### 1. Fábrica única de clientes
Todos los clientes Azure se crean desde una única clase:
- Evita duplicación de lógica de autenticación
- Centraliza configuración
- Simplifica mantenimiento

---

### 2. Autenticación basada en tokens
- Uso de Azure AD tokens
- `get_bearer_token_provider`
- No se usan API keys en Azure OpenAI
- Renovación automática de tokens

---

### 3. Configuración por variables de entorno
Toda la configuración proviene de variables de entorno:
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_DEPLOYMENT`
- `AZURE_SEARCH_ENDPOINT`
- etc.

Permite:
- Ejecución local
- CI/CD
- Despliegue en Azure

---

## Problema detectado (importante)

Error:

```

AttributeError: 'Clients' object has no attribute 'get_gpt_client'

```

Causa:
- El código de LLM espera un método que no existe en `Clients`

Método correcto:

```

get_oai_client()

````

Solución:

O bien cambiar `llm.py`:

```python id="r2"
client = clients.get_oai_client()
````

O añadir alias:

```python id="r3"
def get_gpt_client(self):
    return self.get_oai_client()
```

---

## Error de conexión observado

```
httpx.ConnectError: [Errno 11001] getaddrinfo failed
```

Causa probable:

* Endpoint de Azure OpenAI mal configurado
* Variable `AZURE_OPENAI_ENDPOINT` incorrecta o vacía
* Problema de DNS o red

---

## Cliente Deep Research

* Usa endpoint `/openai/v1/`
* No usa `AzureOpenAI`
* Usa cliente `OpenAI` estándar
* Requiere token Azure AD como API key
* Token se genera en cada llamada (no se cachea)

---

## Dependencias principales

* openai
* azure-identity
* azure-search-documents
* azure-ai-documentintelligence
* azure-storage-blob

---

## Flujo de ejecución

```
main.py
  → orchestrator
      → llm.py
          → clients.py
              → Azure OpenAI / servicios Azure
```

---

## Resumen

Este proyecto es una capa de orquestación ligera sobre Azure OpenAI con foco en:

* autenticación centralizada
* soporte multi-entorno (local / Azure)
* integración modular con servicios Azure
* separación clara entre orquestación y ejecución LLM