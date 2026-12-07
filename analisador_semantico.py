
import sys

from analisador_lexico import AnalisadorLexico, ler_arquivo
from analisador_sintatico import testar_integracao, analisar_sintaticamente


class AnalisadorSemantico:

    def __init__(self, tokens):
        self.tokens = tokens
        self.posicao = 0

        self.tabela_simbolos = {}
        self.deslocamento = 0

        self.erros = []
        self.codigo_intermediario = []

        self.contador_temporarios = 0
        self.contador_rotulos = 0

    # =====================================================
    # FUNCOES AUXILIARES
    # =====================================================

    def token_atual(self):
        if self.posicao < len(self.tokens):
            return self.tokens[self.posicao]
        return None

    def avancar(self):
        token = self.token_atual()
        if token is not None:
            self.posicao += 1
        return token

    def lexema_atual(self):
        token = self.token_atual()
        return token["lexema"] if token else None

    def tipo_atual(self):
        token = self.token_atual()
        return token["tipo"] if token else None

    def aceitar(self, lexema):
        if self.lexema_atual() == lexema:
            return self.avancar()
        return None

    def consumir(self, lexema):
        if self.aceitar(lexema) is None:
            self.erros.append(
                f"Erro interno: esperado '{lexema}', "
                f"encontrado '{self.lexema_atual()}'."
            )

    def novo_temporario(self):
        self.contador_temporarios += 1
        return f"t{self.contador_temporarios}"

    def novo_rotulo(self):
        self.contador_rotulos += 1
        return f"L{self.contador_rotulos}"

    def erro(self, mensagem):
        self.erros.append(mensagem)

    # =====================================================
    # ANALISE DO PROGRAMA
    # =====================================================

    def analisar_programa(self):
        self.consumir("public")
        self.consumir("class")

        if self.tipo_atual() == "IDENTIFICADOR":
            self.avancar()

        self.consumir("{")
        self.consumir("public")
        self.consumir("static")
        self.consumir("void")

        if self.tipo_atual() == "IDENTIFICADOR":
            self.avancar()

        self.consumir("(")
        self.consumir(")")
        self.consumir("{")

        comandos = self.analisar_comandos("}")

        self.consumir("}")
        self.consumir("}")

        return comandos

    def analisar_comandos(self, delimitador):
        comandos = []

        while (
            self.token_atual() is not None
            and self.lexema_atual() != delimitador
        ):
            posicao_anterior = self.posicao
            lexema = self.lexema_atual()

            if lexema in ("int", "float", "char"):
                comandos.append(self.analisar_declaracao())

            elif lexema == "if":
                comandos.append(self.analisar_if())

            elif self.tipo_atual() == "IDENTIFICADOR":
                comandos.append(self.analisar_atribuicao())

            else:
                self.erro(
                    f"Comando inesperado: '{lexema}'."
                )
                self.avancar()

            if self.posicao == posicao_anterior:
                self.avancar()

        return comandos

    # =====================================================
    # DECLARACOES
    # =====================================================

    def analisar_declaracao(self):
        tipo = self.avancar()["lexema"]

        nome = None

        if self.tipo_atual() == "IDENTIFICADOR":
            nome = self.avancar()["lexema"]

        self.consumir(";")

        return {
            "classe": "declaracao",
            "tipo": tipo,
            "nome": nome
        }

    # =====================================================
    # ATRIBUICOES
    # =====================================================

    def analisar_atribuicao(self):
        nome = self.avancar()["lexema"]

        self.consumir("=")

        expressao = self.analisar_expressao()

        self.consumir(";")

        return {
            "classe": "atribuicao",
            "nome": nome,
            "expressao": expressao
        }

    # =====================================================
    # ESTRUTURA IF / ELSE
    # =====================================================

    def analisar_if(self):
        self.consumir("if")
        self.consumir("(")

        esquerda = self.analisar_expressao()

        operador = self.lexema_atual()

        if operador in ("==", "!=", "<", ">"):
            self.avancar()
        else:
            self.erro("Operador relacional esperado.")
            operador = ">"

        direita = self.analisar_expressao()

        self.consumir(")")
        self.consumir("{")

        bloco_if = self.analisar_comandos("}")

        self.consumir("}")

        bloco_else = None

        if self.aceitar("else"):
            self.consumir("{")

            bloco_else = self.analisar_comandos("}")

            self.consumir("}")

        return {
            "classe": "if",
            "esquerda": esquerda,
            "operador": operador,
            "direita": direita,
            "bloco_if": bloco_if,
            "bloco_else": bloco_else
        }

    # =====================================================
    # EXPRESSOES ARITMETICAS
    # =====================================================

    def analisar_expressao(self):
        no = self.analisar_termo()

        while self.lexema_atual() in ("+", "-"):
            operador = self.avancar()["lexema"]
            direita = self.analisar_termo()

            no = {
                "classe": "binaria",
                "operador": operador,
                "esquerda": no,
                "direita": direita
            }

        return no

    def analisar_termo(self):
        no = self.analisar_fator()

        while self.lexema_atual() in ("*", "/"):
            operador = self.avancar()["lexema"]
            direita = self.analisar_fator()

            no = {
                "classe": "binaria",
                "operador": operador,
                "esquerda": no,
                "direita": direita
            }

        return no

    def analisar_fator(self):
        if self.aceitar("("):
            no = self.analisar_expressao()
            self.consumir(")")
            return no

        token = self.token_atual()

        if token is None:
            self.erro("Expressao incompleta.")
            return {"classe": "invalido"}

        if token["tipo"] == "IDENTIFICADOR":
            self.avancar()

            return {
                "classe": "identificador",
                "nome": token["lexema"]
            }

        if token["tipo"] in ("INTEIRO", "REAL"):
            self.avancar()

            tipo = (
                "float"
                if token["tipo"] == "REAL"
                else "int"
            )

            return {
                "classe": "literal",
                "tipo": tipo,
                "valor": token["lexema"]
            }

        if token["tipo"] == "CARACTERE":
            self.avancar()

            return {
                "classe": "literal",
                "tipo": "char",
                "valor": token["lexema"]
            }

        self.erro(
            f"Elemento invalido na expressao: {token['lexema']}."
        )

        self.avancar()

        return {"classe": "invalido"}

    # =====================================================
    # ANALISE SEMANTICA DAS DECLARACOES
    # =====================================================

    def declarar_variavel(self, comando):
        nome = comando["nome"]
        tipo = comando["tipo"]

        if not nome:
            return

        if nome in self.tabela_simbolos:
            self.erro(
                f"Variavel '{nome}' declarada mais de uma vez."
            )
            return

        larguras = {
            "int": 4,
            "float": 8,
            "char": 1
        }

        largura = larguras[tipo]

        self.tabela_simbolos[nome] = {
            "lexema": nome,
            "tipo": tipo,
            "largura": largura,
            "deslocamento": self.deslocamento
        }

        self.deslocamento += largura

    # =====================================================
    # AVALIACAO DE EXPRESSOES E TIPOS
    # =====================================================

    def avaliar_expressao(self, no):
        if no is None:
            return "erro", None

        classe = no["classe"]

        if classe == "literal":
            return no["tipo"], no["valor"]

        if classe == "identificador":
            nome = no["nome"]

            if nome not in self.tabela_simbolos:
                self.erro(
                    f"Variavel '{nome}' utilizada antes de ser declarada."
                )
                return "erro", None

            return self.tabela_simbolos[nome]["tipo"], nome

        if classe == "binaria":

            tipo_esq, lugar_esq = self.avaliar_expressao(
                no["esquerda"]
            )

            tipo_dir, lugar_dir = self.avaliar_expressao(
                no["direita"]
            )

            if tipo_esq == "erro" or tipo_dir == "erro":
                return "erro", None

            if tipo_esq not in ("int", "float") or tipo_dir not in ("int", "float"):
                self.erro(
                    "Erro de tipo: char nao pode participar "
                    "de operacoes aritmeticas."
                )
                return "erro", None

            tipo_resultado = (
                "float"
                if "float" in (tipo_esq, tipo_dir)
                else "int"
            )

            if tipo_resultado == "float":

                if tipo_esq == "int":
                    convertido = self.novo_temporario()

                    self.codigo_intermediario.append(
                        f"{convertido} = float({lugar_esq})"
                    )

                    lugar_esq = convertido

                if tipo_dir == "int":
                    convertido = self.novo_temporario()

                    self.codigo_intermediario.append(
                        f"{convertido} = float({lugar_dir})"
                    )

                    lugar_dir = convertido

            temporario = self.novo_temporario()

            self.codigo_intermediario.append(
                f"{temporario} = {lugar_esq} "
                f"{no['operador']} {lugar_dir}"
            )

            return tipo_resultado, temporario

        return "erro", None

    # =====================================================
    # ANALISE DE ATRIBUICOES
    # =====================================================

    def analisar_atribuicao_semantica(self, comando):
        nome = comando["nome"]

        if nome not in self.tabela_simbolos:
            self.erro(
                f"Variavel '{nome}' utilizada antes de ser declarada."
            )

            self.avaliar_expressao(comando["expressao"])
            return

        tipo_destino = self.tabela_simbolos[nome]["tipo"]

        tipo_expr, lugar = self.avaliar_expressao(
            comando["expressao"]
        )

        if tipo_expr == "erro":
            return

        if tipo_destino == tipo_expr:
            self.codigo_intermediario.append(
                f"{nome} = {lugar}"
            )

        elif tipo_destino == "float" and tipo_expr == "int":
            convertido = self.novo_temporario()

            self.codigo_intermediario.append(
                f"{convertido} = float({lugar})"
            )

            self.codigo_intermediario.append(
                f"{nome} = {convertido}"
            )

        elif tipo_destino == "int" and tipo_expr == "float":
            self.erro(
                f"Erro de tipo: nao e permitido atribuir float "
                f"a variavel int '{nome}'."
            )

        else:
            self.erro(
                f"Erro de tipo: atribuicao incompatível para "
                f"a variavel '{nome}'."
            )

    # =====================================================
    # ANALISE DAS CONDICOES
    # =====================================================

    def analisar_condicao(self, comando):
        tipo_esq, lugar_esq = self.avaliar_expressao(
            comando["esquerda"]
        )

        tipo_dir, lugar_dir = self.avaliar_expressao(
            comando["direita"]
        )

        if tipo_esq == "erro" or tipo_dir == "erro":
            return None

        if tipo_esq not in ("int", "float") or tipo_dir not in ("int", "float"):
            self.erro(
                "Erro de tipo: char nao pode participar "
                "de comparacoes relacionais."
            )
            return None

        if "float" in (tipo_esq, tipo_dir):

            if tipo_esq == "int":
                convertido = self.novo_temporario()

                self.codigo_intermediario.append(
                    f"{convertido} = float({lugar_esq})"
                )

                lugar_esq = convertido

            if tipo_dir == "int":
                convertido = self.novo_temporario()

                self.codigo_intermediario.append(
                    f"{convertido} = float({lugar_dir})"
                )

                lugar_dir = convertido

        temporario = self.novo_temporario()

        self.codigo_intermediario.append(
            f"{temporario} = {lugar_esq} "
            f"{comando['operador']} {lugar_dir}"
        )

        return temporario

    # =====================================================
    # PROCESSAMENTO DOS COMANDOS
    # =====================================================

    def processar_comandos(self, comandos):

        for comando in comandos:

            classe = comando["classe"]

            if classe == "declaracao":
                self.declarar_variavel(comando)

            elif classe == "atribuicao":
                self.analisar_atribuicao_semantica(comando)

            elif classe == "if":

                condicao = self.analisar_condicao(comando)

                rotulo_falso = self.novo_rotulo()
                rotulo_fim = self.novo_rotulo()

                if condicao is not None:
                    self.codigo_intermediario.append(
                        f"if False {condicao} goto {rotulo_falso}"
                    )

                self.processar_comandos(
                    comando["bloco_if"]
                )

                if comando["bloco_else"] is not None:

                    self.codigo_intermediario.append(
                        f"goto {rotulo_fim}"
                    )

                    self.codigo_intermediario.append(
                        f"{rotulo_falso}:"
                    )

                    self.processar_comandos(
                        comando["bloco_else"]
                    )

                    self.codigo_intermediario.append(
                        f"{rotulo_fim}:"
                    )

                else:
                    self.codigo_intermediario.append(
                        f"{rotulo_falso}:"
                    )

    # =====================================================
    # IMPRESSAO DA TABELA DE SIMBOLOS
    # =====================================================

    def imprimir_tabela_simbolos(self):

        print("\nTABELA DE SIMBOLOS")
        print("-" * 65)

        print(
            f"{'LEXEMA':<18}"
            f"{'TIPO':<12}"
            f"{'LARGURA':<14}"
            f"{'DESLOCAMENTO':<16}"
        )

        print("-" * 65)

        for simbolo in self.tabela_simbolos.values():

            print(
                f"{simbolo['lexema']:<18}"
                f"{simbolo['tipo']:<12}"
                f"{simbolo['largura']:<14}"
                f"{simbolo['deslocamento']:<16}"
            )

        if not self.tabela_simbolos:
            print("Nenhuma variavel declarada.")

        print("-" * 65)

    # =====================================================
    # EXECUCAO PRINCIPAL
    # =====================================================

    def executar(self):

        comandos = self.analisar_programa()

        self.processar_comandos(comandos)

        self.imprimir_tabela_simbolos()

        if self.erros:

            print("\nRESULTADO DA ANALISE SEMANTICA: ERROS ENCONTRADOS")

            for numero, mensagem in enumerate(self.erros, start=1):
                print(f"{numero}. {mensagem}")

            print(
                "\nCodigo intermediario nao sera gerado "
                "porque existem erros semanticos."
            )

            return False

        print("\nRESULTADO DA ANALISE SEMANTICA: PROGRAMA SEM ERROS")

        print("\nCODIGO INTERMEDIARIO (TAC)")
        print("-" * 65)

        for linha in self.codigo_intermediario:
            print(linha)

        print("-" * 65)

        return True


# =========================================================
# INTEGRACAO COM OS TRABALHOS 1 E 2
# =========================================================

def executar_arquivo(nome_arquivo):

    try:
        codigo = ler_arquivo(nome_arquivo)

    except Exception as erro:
        print(f"Erro ao abrir arquivo: {erro}")
        return False

    # Analise lexica e sintatica dos trabalhos anteriores.
    entrada = testar_integracao(nome_arquivo)

    if entrada is None:
        print("\nAnalise interrompida por erro lexico.")
        return False

    resultado_sintatico = analisar_sintaticamente(entrada)

    if not resultado_sintatico:
        print("\nAnalise interrompida por erro sintatico.")
        return False

    # Obtem os tokens para a etapa semantica.
    analisador_lexico = AnalisadorLexico(codigo)
    tokens = analisador_lexico.analisar()

    if any(token.get("tipo") == "ERROR" for token in tokens):
        print("\nAnalise interrompida por erro lexico.")
        return False

    analisador = AnalisadorSemantico(tokens)

    return analisador.executar()


# =========================================================
# PROGRAMA PRINCIPAL
# =========================================================

if __name__ == "__main__":

    if len(sys.argv) < 2:

        print("Informe o arquivo Java para analisar.")

        print(
            "Exemplo: python analisador_semantico.py "
            "Exemplo1_SucessoTAC.java"
        )

    else:
        executar_arquivo(sys.argv[1])
