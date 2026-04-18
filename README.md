# language_detector

Repositório criado para a aula de Python da Pós Graduação em IA Generativa, com o objetivo de criar um identificador de idioma por frequência de letras.

## Instalação

1. Crie um ambiente virtual (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Como rodar

O arquivo principal é `src/process_text.py`.

Para executar com a URL padrão já definida no script:

```bash
python src/process_text.py
```

### Exemplos de URLs suportadas

No início de `src/process_text.py`, há exemplos de URLs para testar texto em diferentes idiomas:

```python
# English
#url = "https://en.wikipedia.org/wiki/Robots.txt"

# Portuguese
#url = "https://repositorio.ufu.br/bitstream/123456789/12775/2/TraducaoAdaptacaoCultural.pdf.txt"

# French
url = "https://forge.apps.education.fr/qcmcam/qcmcam/-/blob/02ad45b723bfaaa67e305a0134bfac49c53f404f/repository/QCMCam/Fran%C3%A7ais/QCM%20Grammaire.txt"
```

Basta deixar a URL ativa desejada e comentar as outras opções. Depois execute:

```bash
python src/process_text.py
```

## Observações

- O script faz download do conteúdo via HTTP e tenta extrair apenas o texto visível, mesmo que a resposta seja HTML.
- O arquivo de referência `data/letter_frequency.csv` contém as frequências de letras usadas para detectar o idioma.
