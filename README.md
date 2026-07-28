# PCI Advisor

Agente inteligente que responde preguntas sobre el estandar PCI DSS v4.0.1 utilizando un enfoque RAG (Retrieval-Augmented Generation) con Groq y el modelo LLaMA 3.3 como motor de lenguaje.

---

## Descripcion general

PCI Advisor permite consultar el contenido del estandar PCI DSS v4.0.1 de forma conversacional. El usuario escribe preguntas en lenguaje natural y el agente responde basandose exclusivamente en el contenido del documento oficial, indicando las paginas de referencia.

---

## Arquitectura de la solucion

```
Usuario
   |
   v
Interfaz (Streamlit)
   |
   | pregunta
   v
Busqueda por relevancia (keyword matching)
utils/pdf_processor.py
   |
   | top-3 chunks relevantes
   v
Construccion del prompt
contexto + pregunta + rol
   |
   v
Groq API - LLaMA 3.3 70b
   |
   | respuesta en espanol
   v
Usuario
```

### Flujo de procesamiento del PDF (primera ejecucion)

```
PCI-DSS-v4_0_1.pdf
      |
      v
Extraccion de texto (PyPDF2)
      |
      v
Division en chunks (~800 palabras con solapamiento de 100)
      |
      v
Guardado en data/chunks.pkl  <-- se reutiliza en ejecuciones siguientes
```

---

## Tecnologias y herramientas

| Herramienta | Version | Uso |
|---|---|---|
| Python | 3.10+ | Lenguaje principal |
| Streamlit | 1.45.1 | Interfaz web del chatbot |
| Groq API | llama-3.3-70b-versatile | Modelo de lenguaje (gratis) |
| PyPDF2 | 3.0.1 | Extraccion de texto del PDF |
| pickle | stdlib | Cache de chunks procesados |

---

## Instrucciones para ejecutar el proyecto

### Requisitos previos

- Python 3.10 o superior
- API Key de Groq (gratuita en [console.groq.com](https://console.groq.com))
- El archivo `PCI-DSS-v4_0_1.pdf` descargado del sitio oficial de PCI SSC

### 1. Clonar el repositorio

```bash
git clone https://github.com/Tatiana0920/pci-advisor.git
cd pci-advisor
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Agregar el PDF

Coloca el archivo del estandar PCI DSS v4.0.1 en la carpeta `data/`:

```
data/
└── PCI-DSS-v4_0_1.pdf
```

El PDF oficial puede descargarse desde: https://www.pcisecuritystandards.org

### 4. Configurar la API Key

Crea el archivo `.streamlit/secrets.toml` basandote en el ejemplo:

```toml
GROQ_API_KEY = "tu-api-key-aqui"
```

### 5. Ejecutar la aplicacion

```bash
streamlit run app.py
```

La aplicacion estara disponible en `http://localhost:8501`

### Despliegue en Streamlit Cloud (gratis)

1. Sube el repositorio a GitHub (sin el PDF y sin `secrets.toml`)
2. Ve a [share.streamlit.io](https://share.streamlit.io) y conecta tu repo
3. En Settings → Secrets agrega: `GROQ_API_KEY = "tu-api-key"`
4. En Settings → Files sube el archivo `PCI-DSS-v4_0_1.pdf` a la ruta `data/PCI-DSS-v4_0_1.pdf`

---

## Ejemplos de preguntas que el agente puede responder

- Que es PCI DSS y a quien aplica?
- Cuales son los 12 requisitos principales del estandar?
- Que requisitos exige PCI DSS para la gestion de contrasenas?
- Como se deben proteger los datos del titular de la tarjeta?
- Que es un QSA y cual es su rol?
- Que cambios introdujo PCI DSS v4.0 respecto a la version anterior?
- Que es el enfoque personalizado en PCI DSS v4.0?
- Que controles se requieren para redes inalambricas?
- Como debe implementarse el cifrado en transito?
- Que es el SAQ y que tipos existen?

---

## Ejemplos de respuestas generadas

**Pregunta:** Que es PCI DSS?

**Respuesta:**
PCI DSS (Payment Card Industry Data Security Standard) es un estandar de seguridad de datos desarrollado para fomentar y mejorar la seguridad de los datos del titular de la tarjeta y facilitar la adopcion generalizada de medidas de seguridad de datos consistentes a nivel mundial. Proporciona una base de requisitos tecnicos y operativos disenados para proteger los datos del titular de la tarjeta.

---

**Pregunta:** Cuales son los 12 requisitos principales?

**Respuesta:**
El estandar PCI DSS v4.0.1 se organiza en 12 requisitos agrupados en 6 objetivos:

Construir y mantener una red y sistemas seguros:
1. Instalar y mantener controles de seguridad de red
2. Aplicar configuraciones seguras a todos los componentes del sistema

Proteger los datos del titular de la tarjeta:
3. Proteger los datos almacenados del titular de la tarjeta
4. Proteger los datos del titular con criptografia durante la transmision
...

---

## Capturas de pantalla

### Interfaz principal

![Interfaz principal](assets/Evidencia1.png)

### Ejemplos de respuestas

![Ejemplo de respuesta 1](assets/Evidencia2.png)

![Ejemplo de respuesta 2](assets/Evidencia3.png)

---

## Estructura del proyecto

```
pci-advisor/
├── app.py                        # Aplicacion principal Streamlit
├── requirements.txt              # Dependencias del proyecto
├── .gitignore                    # Archivos excluidos del repositorio
├── README.md                     # Este archivo
├── assets/
│   ├── interfaz.png              # Captura de la interfaz
│   └── respuesta.png             # Captura de una respuesta
├── utils/
│   ├── __init__.py
│   └── pdf_processor.py          # Procesamiento del PDF y busqueda RAG
├── data/
│   └── PCI-DSS-v4_0_1.pdf        # PDF del estandar (no incluido en el repo)
└── .streamlit/
    └── secrets.toml.example      # Plantilla para la API key
```
