import requests
from requests.exceptions import RequestException
from unidecode import unidecode
import re
import pandas as pd
from urllib.parse import urlparse



url = input("Digite a URL do texto a ser analisado: ").strip()

def import_text_references():
    ref = pd.read_csv("data/letter_frequency.csv", index_col=0, sep=';')

    # Converter valores percentuais para decimais
    for col in ref.columns:
        ref[col] = ref[col].astype(str).str.replace('%', '').str.replace('*', '').astype(float) / 100
    return ref

def import_text_from_url(url):
    parsed_url = urlparse(url)
    if not parsed_url.scheme or not parsed_url.netloc:
        raise ValueError(f"URL inválida: {url}")

    try:
        response = requests.get(url, timeout=10)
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

def limpar_texto(texto):
    texto_sem_acentos = unidecode(texto)
    texto_limpo = re.sub(r'[^a-zA-Z\s]', '', texto_sem_acentos)
    return texto_limpo

def frequencia_letras(texto):
    frequencia = {}
    for letra in texto:
        if letra.isalpha():
            letra = letra.lower()
            frequencia[letra] = frequencia.get(letra, 0) + 1
    return frequencia

def detectar_idioma_completo(texto):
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