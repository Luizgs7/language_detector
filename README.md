# language_detector

Repositório criado para a aula de Python da Pós Graduação em IA Generativa, com o objetivo de criar um identificador de idioma por frequência de letras. O script analisa a frequência de letras em um texto obtido de uma URL e detecta o idioma mais provável.

## Instalação

1. **Crie um ambiente virtual** (recomendado para isolar dependências):
   - Com `venv` (padrão do Python):
     ```bash
     python -m venv venv
     # No Windows:
     venv\Scripts\activate
     # No Linux/Mac:
     source venv/bin/activate
     ```
   - Ou com Conda (se preferir):
     ```bash
     conda create -n language_detector python=3.x
     conda activate language_detector
     ```

2. **Instale as dependências** no ambiente ativado:
   ```bash
   pip install -r requirements.txt
   ```

## Como usar

O arquivo principal é `src/process_text.py`. O script solicita uma URL via entrada do usuário, baixa o texto, processa e detecta o idioma.

Para executar:
```bash
python src/process_text.py
```

Quando executado, o script pedirá: "Digite a URL do texto a ser analisado: ". Cole ou digite a URL e pressione Enter.

### Exemplos de URLs para testar

Você pode usar as seguintes URLs de exemplo (copie e cole quando solicitado):

- **Inglês**: `https://vimhelp.org/filetype.txt.html`
- **Português**: `https://repositorio.ufu.br/bitstream/123456789/12775/2/TraducaoAdaptacaoCultural.pdf.txt`
- **Alemão**: `https://www.barfussschuhe.ch/`
- **Francês**: `https://forge.apps.education.fr/qcmcam/qcmcam/-/blob/02ad45b723bfaaa67e305a0134bfac49c53f404f/repository/QCMCam/Fran%C3%A7ais/QCM%20Grammaire.txt`

## Observações

- O script faz download do conteúdo via HTTP e tenta extrair apenas o texto visível, mesmo que a resposta seja HTML.
- O arquivo de referência `data/letter_frequency.csv` contém as frequências de letras usadas para detectar o idioma.
- Certifique-se de que o ambiente virtual está ativado antes de executar o script.