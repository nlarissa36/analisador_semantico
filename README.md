# Trabalho 3 – Análise Semântica e Geração de Código Intermediário

Projeto desenvolvido em **Python** para a disciplina de **Compiladores**, dando continuidade aos trabalhos de implementação do analisador léxico (Trabalho 1) e do analisador sintático (Trabalho 2).

O objetivo deste trabalho é implementar um analisador semântico capaz de verificar a consistência semântica de programas escritos em Java e gerar código intermediário, utilizando a representação de **Código de Três Endereços (TAC)**.

## 📌 Funcionalidades

- Integração com o analisador léxico.
- Integração com o analisador sintático.
- Construção da tabela de símbolos.
- Registro de identificadores, tipos, larguras e endereços relativos.
- Identificação de variáveis redeclaradas.
- Verificação de variáveis utilizadas antes da declaração.
- Verificação de compatibilidade entre tipos de dados.
- Conversão implícita de `int` para `float`.
- Identificação de atribuições incompatíveis.
- Geração de código intermediário (TAC).
- Utilização de variáveis temporárias e rótulos em estruturas condicionais `if/else`.

## 🛠️ Tecnologias utilizadas

- **Python 3** – implementação dos analisadores.
- **Java** – linguagem dos programas utilizados como entrada.

## 📂 Estrutura do projeto

```text
trabalho3_compiladores/
│
├── analisador_lexico.py
├── analisador_sintatico.py
├── analisador_semantico.py
│
├── Exemplo1_SucessoTAC.java
├── Exemplo2_ErroEscopo.java
├── Exemplo3_ErroTipos.java
└── Exemplo4_Char.java
```

## ⚙️ Como executar

### 1. Pré-requisitos

- Python 3 instalado.
- Terminal ou PowerShell.
- Arquivos do projeto na mesma pasta.

### 2. Acessar a pasta do projeto

Abra o terminal na pasta onde os arquivos estão salvos.

### 3. Executar o analisador

Utilize o comando:

```bash
python analisador_semantico.py Exemplo1_SucessoTAC.java
```

## 🧪 Exemplos de testes

O projeto possui quatro arquivos para testar o funcionamento do analisador.

| Arquivo | Objetivo | Resultado esperado |
|---|---|---|
| `Exemplo1_SucessoTAC.java` | Testar um programa correto | Análise semântica aprovada e geração de TAC |
| `Exemplo2_ErroEscopo.java` | Testar redeclaração e variável não declarada | Identificação de erros semânticos |
| `Exemplo3_ErroTipos.java` | Testar incompatibilidade de tipos | Identificação de erros de atribuição |
| `Exemplo4_Char.java` | Testar variável do tipo `char` | Análise semântica aprovada e geração de TAC |

### Executar todos os exemplos

Execute um comando por vez:

```bash
python analisador_semantico.py Exemplo1_SucessoTAC.java
python analisador_semantico.py Exemplo2_ErroEscopo.java
python analisador_semantico.py Exemplo3_ErroTipos.java
python analisador_semantico.py Exemplo4_Char.java
```

## 📊 Tabela de símbolos

O analisador constrói uma tabela contendo as informações das variáveis declaradas:

- **Identificador:** nome da variável.
- **Tipo:** tipo de dado (`int`, `float` ou `char`).
- **Largura:** quantidade de bytes ocupada pelo tipo.
- **Endereço relativo:** posição da variável na memória.

As larguras utilizadas são:

| Tipo | Largura |
|---|---:|
| `int` | 4 bytes |
| `float` | 8 bytes |
| `char` | 1 byte |

## 💻 Geração de código intermediário (TAC)

Quando o programa não apresenta erros léxicos, sintáticos ou semânticos, o analisador gera o código intermediário.

A geração utiliza temporários para representar os resultados das operações e rótulos para controlar o fluxo de execução das estruturas condicionais.

Exemplo:

```text
t1 = a + 5
t2 = t1 * 2
b = t2
t3 = b > 20
