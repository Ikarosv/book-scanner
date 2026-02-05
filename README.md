Para conseguir emitir o OCR é preciso baixar o Tesseract, link: [Baixe Aqui](https://github.com/UB-Mannheim/tesseract/wiki)
**Lembre-se**: Instale o pacote de Português!

Após a instalação coloque o tesseract no path.

# Passo a passo para inserir no PATH

## 1. Localize a pasta de instalação

Primeiro, você precisa saber onde o Tesseract foi instalado. O padrão geralmente é:

- `C:\Program Files\Tesseract-OCR`
- Ou `C:\Users\SeuUsuario\AppData\Local\Tesseract-OCR`

## 2. Abra as Variáveis de Ambiente

1. Pressione a tecla Windows e digite "Variáveis de Ambiente".

2. Selecione a opção "Editar as variáveis de ambiente do sistema".

3. Na janela que abrir, clique no botão Variáveis de Ambiente... (no canto inferior direito).

## 3. Edite o PATH

1. Na seção Variáveis do Sistema (a parte de baixo), procure pela variável chamada Path e selecione-a.

2. Clique em Editar....

3. Na nova lista que aparecer, clique em Novo e cole o caminho que você copiou no passo 1 (ex: C:\Program Files\Tesseract-OCR).

4. Clique em OK em todas as janelas para salvar.

## 4. Teste se funcionou

Para garantir que o sistema reconheceu a mudança, você precisa reiniciar qualquer terminal que esteja aberto.

1. Abra o Prompt de Comando (CMD) ou PowerShell.

2. Digite o seguinte comando e aperte Enter:

```bash
tesseract --version
```

3. Se aparecer a versão do Tesseract, está configurado corretamente! Se aparecer "comando não reconhecido", revise se o caminho colado no passo 3 está exatamente onde o `.exe` se encontra.

# Rodando o projeto

## Instalando dependências

Comece rodando o seguinte comando criar o ambiente virtual:

```bash
python -m venv .venv
```

Para ativar o ambiente virtual:

```bash
.\.venv\Scripts\activate
```

Caso seja pelo **powershell**:

```bash
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Criando o .env

Duplique o arquivo .env.sample e o renomeie para `.env`
Preencha as chaves com as informações necessárias.

## Começando a rodar o projeto

Primeiro certifique-se de que os arquivos que deseja scanear estejam na pasta input.

Após isso comece rodando o arquivo main.py:

```bash
python main.py
```

Para conseguir o pdf com OCR execute o arquivo `./src/make_pdf.py`:

```bash
python ./src/make_pdf.py
```

Saída no arquivo: `./Livro_Digitalizado_OCR.pdf`
