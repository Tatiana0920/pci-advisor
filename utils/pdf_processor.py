import PyPDF2
import re
from typing import List, Dict


def procesar_pdf(ruta_pdf: str, tamano_chunk: int = 800, solapamiento: int = 100) -> List[Dict]:
    """
    Lee el PDF y lo divide en chunks de texto con metadatos de página.

    Args:
        ruta_pdf: Ruta al archivo PDF.
        tamano_chunk: Cantidad aproximada de palabras por chunk.
        solapamiento: Palabras compartidas entre chunks consecutivos.

    Returns:
        Lista de dicts con 'texto', 'pagina_inicio' y 'pagina_fin'.
    """
    chunks = []

    with open(ruta_pdf, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        total_paginas = len(reader.pages)

        # Extraer texto página por página
        paginas = []
        for i, page in enumerate(reader.pages):
            texto = page.extract_text() or ""
            texto = limpiar_texto(texto)
            if texto.strip():
                paginas.append({"pagina": i + 1, "texto": texto})

    # Unir todo el texto manteniendo referencia de página
    palabras_con_pagina = []
    for p in paginas:
        palabras = p["texto"].split()
        for palabra in palabras:
            palabras_con_pagina.append({"palabra": palabra, "pagina": p["pagina"]})

    # Dividir en chunks con solapamiento
    i = 0
    while i < len(palabras_con_pagina):
        fragmento = palabras_con_pagina[i : i + tamano_chunk]
        if not fragmento:
            break

        texto_chunk = " ".join(w["palabra"] for w in fragmento)
        pagina_inicio = fragmento[0]["pagina"]
        pagina_fin = fragmento[-1]["pagina"]

        chunks.append({
            "texto": texto_chunk,
            "pagina_inicio": pagina_inicio,
            "pagina_fin": pagina_fin,
        })

        i += tamano_chunk - solapamiento

    return chunks


def limpiar_texto(texto: str) -> str:
    """Elimina caracteres extraños y normaliza espacios."""
    texto = re.sub(r'\s+', ' ', texto)
    texto = re.sub(r'[^\x20-\x7Eáéíóúüñ¿¡ÁÉÍÓÚÜÑ.,;:()\[\]{}\-\'/°%@#&*+=<>]', ' ', texto)
    return texto.strip()


def buscar_chunks_relevantes(pregunta: str, chunks: List[Dict], top_k: int = 5) -> str:
    """
    Búsqueda por palabras clave (TF simple).
    Devuelve los top_k chunks más relevantes como un único string de contexto.

    Args:
        pregunta: Pregunta del usuario.
        chunks: Lista de chunks procesados.
        top_k: Cantidad de chunks a retornar.

    Returns:
        Texto concatenado de los chunks más relevantes.
    """
    # Normalizar pregunta
    palabras_pregunta = set(
        re.sub(r'[^a-záéíóúüñ ]', '', pregunta.lower()).split()
    )

    # Palabras vacías en español a ignorar
    stopwords = {
        'el', 'la', 'los', 'las', 'un', 'una', 'de', 'del', 'en', 'y', 'a',
        'que', 'es', 'se', 'no', 'por', 'con', 'para', 'su', 'al', 'lo',
        'como', 'más', 'pero', 'sus', 'le', 'ya', 'o', 'fue', 'este',
        'ha', 'si', 'sobre', 'ser', 'son', 'hay', 'qué', 'cuál', 'cuáles',
        'cómo', 'cuándo', 'dónde', 'quién', 'tiene', 'tienen',
    }
    palabras_clave = palabras_pregunta - stopwords

    if not palabras_clave:
        palabras_clave = palabras_pregunta

    # Puntuar cada chunk
    puntuaciones = []
    for idx, chunk in enumerate(chunks):
        texto_lower = chunk["texto"].lower()
        score = sum(1 for p in palabras_clave if p in texto_lower)
        puntuaciones.append((score, idx))

    # Ordenar y tomar los mejores
    puntuaciones.sort(key=lambda x: x[0], reverse=True)
    mejores = puntuaciones[:top_k]

    # Ordenar por posición original (coherencia de lectura)
    mejores.sort(key=lambda x: x[1])

    # Construir contexto
    partes = []
    for score, idx in mejores:
        chunk = chunks[idx]
        partes.append(
            f"[Páginas {chunk['pagina_inicio']}-{chunk['pagina_fin']}]\n{chunk['texto']}"
        )

    return "\n\n---\n\n".join(partes)
