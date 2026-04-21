import re
from collections import Counter
from typing import Any, Dict, List, Tuple, Union
from urllib.parse import urlparse
import pathlib

import pandas as pd
import requests
from requests.exceptions import RequestException
from unidecode import unidecode


# Variáveis de configuração
TIMEOUT = 10
DATA_DIR = pathlib.Path(__file__).parent.parent / "data"
CSV_FILE = DATA_DIR / "letter_frequency.csv"

# Input da URL do texto a ser analisado
url = input("Digite a URL do texto a ser analisado: ").strip()


def import_text_references() -> pd.DataFrame:
    """
    Carrega e processa o arquivo CSV de frequências de letras de referência.
    
    Returns:
        pd.DataFrame: DataFrame com frequências normalizadas por idioma.
    """
    ref = pd.read_csv(CSV_FILE, index_col=0, sep=';')

    # Converter valores percentuais para decimais
    for col in ref.columns:
        ref[col] = ref[col].astype(str).str.replace('%', '').str.replace('*', '').astype(float) / 100
    return ref

def import_text_from_url(url: str) -> str:
    """
    Baixa e extrai texto de uma URL, removendo tags HTML e scripts.
    
    Args:
        url (str): URL do texto a ser baixado.
    
    Returns:
        str: Texto extraído e limpo.
    
    Raises:
        ValueError: Se a URL for inválida ou o conteúdo não for textual.
        RuntimeError: Se houver falha no acesso à URL.
    """
    parsed_url = urlparse(url)
    if not parsed_url.scheme or not parsed_url.netloc:
        raise ValueError(f"URL inválida: {url}")

    try:
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()
    except RequestException as exc:
        raise RuntimeError(f"Falha ao acessar o URL {url}: {exc}") from exc

    content_type = response.headers.get("Content-Type", "").lower()
    if content_type and not any(media in content_type for media in ("text/", "html", "xml", "application/xhtml+xml")):
        raise ValueError(f"Conteúdo não textual não suportado: {content_type}")

    texto = response.text
    texto = re.sub(r'(?is)<(script|style).*?>.*?</\1>', ' ', texto)
    texto = re.sub(r'<[^>]+>', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def limpar_texto(texto: str) -> str:
    """
    Remove acentos e caracteres não alfabéticos do texto, deixando apenas letras e espaços.
    
    Args:
        texto (str): Texto original.
    
    Returns:
        str: Texto limpo.
    """
    texto_sem_acentos = unidecode(texto)
    texto_limpo = re.sub(r'[^a-zA-Z\s]', '', texto_sem_acentos)
    return texto_limpo

def frequencia_letras(texto: str) -> Dict[str, int]:
    """
    Calcula a frequência de letras alfabéticas em minúsculas no texto.
    
    Args:
        texto (str): Texto a ser analisado.
    
    Returns:
        Dict[str, int]: Dicionário com letras como chaves e contagens como valores.
    """
    frequencia = {}
    for letra in texto:
        if letra.isalpha():
            letra = letra.lower()
            frequencia[letra] = frequencia.get(letra, 0) + 1
    return frequencia

def detectar_idioma_completo(texto: str) -> Dict[str, Any]:
    """
    Detecta o idioma do texto baseado na frequência de letras usando distância euclidiana.
    
    Args:
        texto (str): Texto limpo para análise.
    
    Returns:
        Dict[str, Any]: Dicionário com idioma detectado, confiança, distância, top 3 e diferença para o segundo.
    """
    # Importa frequencias de Referência para cada idioma
    ref = import_text_references()

    # Calcula a frequência de letras do texto e normaliza
    freq_texto = frequencia_letras(texto)
    total_letras = sum(freq_texto.values())
    freq_texto_normalizada = {letra: count / total_letras for letra, count in freq_texto.items()}
    
    # Calcula a distância euclidiana para cada idioma
    distancias = {}
    for idioma in ref.columns:
        distancia_quadrada = sum((freq_texto_normalizada.get(letra, 0) - ref.loc[letra, idioma]) ** 2 for letra in ref.index)
        distancias[idioma] = distancia_quadrada ** 0.5
    
    # Idioma mais provável
    idiomas_ordenados = sorted(distancias.items(), key=lambda x: x[1])
    idioma_detectado, distancia_minima = idiomas_ordenados[0]
    
    # Calcular confiança
    confianca = 1 - (distancia_minima / max(distancias.values()))
    
    # Diferença para o segundo lugar
    diferenca_para_segundo = idiomas_ordenados[1][1] - distancia_minima
    
    return {
        'idioma': idioma_detectado,
        'confianca': round(confianca * 100, 2),
        'distancia': round(distancia_minima, 4),
        'top_3': [(idioma, round(dist, 4)) for idioma, dist in idiomas_ordenados[:3]],
        'diferenca_para_segundo': round(diferenca_para_segundo, 4)
    }

if __name__ == "__main__":
    text = import_text_from_url(url)
    print("Text imported successfully!")
    text = limpar_texto(text)
    print("Text cleaned successfully!")
    
    resultado = detectar_idioma_completo(text)
    print(f"\n=== RESULTADO DA DETECÇÃO ===")
    print(f"Idioma detectado: {resultado['idioma']}")
    print(f"Confiança: {resultado['confianca']}%")
    print(f"Distância euclidiana: {resultado['distancia']}")
    print(f"\nTop 3 idiomas mais prováveis:")
    for i, (idioma, dist) in enumerate(resultado['top_3'], 1):
        print(f"  {i}. {idioma} (distância: {dist})")
    print(f"\nDiferença para o segundo lugar: {resultado['diferenca_para_segundo']}")