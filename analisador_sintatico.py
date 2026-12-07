
import textwrap
from analisador_lexico import AnalisadorLexico, ler_arquivo


# ============================================================
# CONVERSAO DOS TOKENS DO ANALISADOR LEXICO
# ============================================================

def converter_tokens(tokens):
    entrada = []

    for token in tokens:
        tipo = token["tipo"]
        lexema = token["lexema"]

        if tipo == "IDENTIFICADOR":
            entrada.append("id")

        elif tipo in ("INTEIRO", "REAL"):
            entrada.append("num")

        elif tipo == "CARACTERE":
            entrada.append("char_lit")

        elif tipo == "ERROR":
            entrada.append("ERRO_LEXICO")

        else:
            entrada.append(lexema)

    entrada.append("$")
    return entrada


# ============================================================
# CONJUNTOS FIRST
# ============================================================

FIRST = {
    "PROG": {"public"},

    "CMDS": {"int", "float", "char", "id", "if", "ε"},

    "CMD": {"int", "float", "char", "id", "if"},

    "DECL": {"int", "float", "char"},

    "TIPO": {"int", "float", "char"},

    "ATRIB": {"id"},

    "IF_STMT": {"if"},

    "SENAO": {"else", "ε"},

    "COND": {"(", "id", "num", "char_lit"},

    "OP_REL": {"==", "!=", "<", ">"},

    "E": {"(", "id", "num", "char_lit"},

    "E'": {"+", "-", "ε"},

    "T": {"(", "id", "num", "char_lit"},

    "T'": {"*", "/", "ε"},

    "F": {"(", "id", "num", "char_lit"}
}


# ============================================================
# CONJUNTOS FOLLOW
# ============================================================

FOLLOW = {
    "PROG": {"$"},

    "CMDS": {"}"},

    "CMD": {"int", "float", "char", "id", "if", "}"},

    "DECL": {"int", "float", "char", "id", "if", "}"},

    "TIPO": {"id"},

    "ATRIB": {"int", "float", "char", "id", "if", "}"},

    "IF_STMT": {"int", "float", "char", "id", "if", "}"},

    "SENAO": {"int", "float", "char", "id", "if", "}"},

    "COND": {")"},

    "OP_REL": {"(", "id", "num", "char_lit"},

    "E": {"==", "!=", "<", ">", ")", ";"},

    "E'": {"==", "!=", "<", ">", ")", ";"},

    "T": {"+", "-", "==", "!=", "<", ">", ")", ";"},

    "T'": {"+", "-", "==", "!=", "<", ">", ")", ";"},

    "F": {"*", "/", "+", "-", "==", "!=", "<", ">", ")", ";"}
}


# ============================================================
# TABELA PREDITIVA LL(1)
# ============================================================

TABELA = {}


def adicionar_regra(nao_terminal, producao, terminais):
    for terminal in terminais:
        TABELA[(nao_terminal, terminal)] = producao


# PROG
adicionar_regra(
    "PROG",
    ["public", "class", "id", "{", "public", "static",
     "void", "id", "(", ")", "{", "CMDS", "}", "}"],
    ["public"]
)


# CMDS
adicionar_regra("CMDS", ["CMD", "CMDS"],
                ["int", "float", "char", "id", "if"])

adicionar_regra("CMDS", ["ε"], ["}"])


# CMD
adicionar_regra("CMD", ["DECL"],
                ["int", "float", "char"])

adicionar_regra("CMD", ["ATRIB"], ["id"])

adicionar_regra("CMD", ["IF_STMT"], ["if"])


# DECL
adicionar_regra("DECL", ["TIPO", "id", ";"],
                ["int", "float", "char"])


# TIPO
adicionar_regra("TIPO", ["int"], ["int"])

adicionar_regra("TIPO", ["float"], ["float"])

adicionar_regra("TIPO", ["char"], ["char"])


# ATRIB
adicionar_regra("ATRIB", ["id", "=", "E", ";"], ["id"])


# IF_STMT
adicionar_regra(
    "IF_STMT",
    ["if", "(", "COND", ")", "{", "CMDS", "}", "SENAO"],
    ["if"]
)


# SENAO
adicionar_regra(
    "SENAO",
    ["else", "{", "CMDS", "}"],
    ["else"]
)

adicionar_regra("SENAO", ["ε"],
                ["int", "float", "char", "id", "if", "}"])


# COND
adicionar_regra(
    "COND",
    ["E", "OP_REL", "E"],
    ["(", "id", "num", "char_lit"]
)


# OPERADORES RELACIONAIS
adicionar_regra("OP_REL", ["=="], ["=="])

adicionar_regra("OP_REL", ["!="], ["!="])

adicionar_regra("OP_REL", ["<"], ["<"])

adicionar_regra("OP_REL", [">"], [">"])


# EXPRESSAO E
adicionar_regra(
    "E",
    ["T", "E'"],
    ["(", "id", "num", "char_lit"]
)


# EXPRESSAO E'
adicionar_regra("E'", ["+", "T", "E'"], ["+"])

adicionar_regra("E'", ["-", "T", "E'"], ["-"])

adicionar_regra("E'", ["ε"],
                ["==", "!=", "<", ">", ")", ";"])


# TERMO T
adicionar_regra(
    "T",
    ["F", "T'"],
    ["(", "id", "num", "char_lit"]
)


# TERMO T'
adicionar_regra("T'", ["*", "F", "T'"], ["*"])

adicionar_regra("T'", ["/", "F", "T'"], ["/"])

adicionar_regra("T'", ["ε"],
                ["+", "-", "==", "!=", "<", ">", ")", ";"])


# FATOR F
adicionar_regra("F", ["(", "E", ")"], ["("])

adicionar_regra("F", ["id"], ["id"])

adicionar_regra("F", ["num"], ["num"])

adicionar_regra("F", ["char_lit"], ["char_lit"])


# ============================================================
# FUNCOES AUXILIARES
# ============================================================

def mostrar_tabela():
    print("\nTABELA PREDITIVA LL(1)")
    print("-" * 70)

    for chave, producao in TABELA.items():
        nao_terminal, terminal = chave
        regra = " ".join(producao)

        print(f"M[{nao_terminal}, {terminal}] = {regra}")


def mostrar_first():
    print("\nCONJUNTOS FIRST")
    print("-" * 70)

    for nao_terminal, conjunto in FIRST.items():
        print(f"FIRST({nao_terminal}) = {conjunto}")


def mostrar_follow():
    print("\nCONJUNTOS FOLLOW")
    print("-" * 70)

    for nao_terminal, conjunto in FOLLOW.items():
        print(f"FOLLOW({nao_terminal}) = {conjunto}")


# ============================================================
# INTEGRACAO COM O ANALISADOR LEXICO
# ============================================================

def testar_integracao(nome_arquivo):
    codigo = ler_arquivo(nome_arquivo)

    lexico = AnalisadorLexico(codigo)
    tokens = lexico.analisar()

    if any(token["tipo"] == "ERROR" for token in tokens):
        print("\nErro lexico encontrado. Analise sintatica nao realizada.")
        return None

    entrada = converter_tokens(tokens)

    return entrada


# ============================================================
# ANALISADOR SINTATICO PREDITIVO LL(1)
# ============================================================

def analisar_sintaticamente(entrada):
    pilha = ["$", "PROG"]

    indice = 0
    passo = 1

    print("\nANALISE SINTATICA")
    print("=" * 100)

    while pilha:

        topo = pilha[-1]
        atual = entrada[indice]

        print(f"\nPASSO: {passo}")
        print(f"PILHA: {' '.join(pilha)}")
        print(f"ENTRADA: {' '.join(entrada[indice:])}")

        # ACEITACAO
        if topo == "$" and atual == "$":
            print("ACAO: ACEITA")
            print("-" * 100)
            print("\nPrograma sintaticamente correto!")
            return True

        # SIMBOLO TERMINAL
        if topo == atual:
            pilha.pop()
            indice += 1

            print(f"ACAO: Consome '{atual}'")

        # PRODUCAO VAZIA
        elif topo == "ε":
            pilha.pop()

            print("ACAO: Remove ε")

        # NAO TERMINAL
        elif (topo, atual) in TABELA:
            producao = TABELA[(topo, atual)]

            pilha.pop()

            if producao != ["ε"]:
                for simbolo in reversed(producao):
                    pilha.append(simbolo)

            print(
                f"ACAO: Aplica {topo} -> {' '.join(producao)}"
            )

        else:
            print("ACAO: ERRO SINTATICO")
            print("-" * 100)

            print(
                f"\nErro sintatico: inesperado '{atual}' "
                f"ao analisar '{topo}'."
            )

            return False

        print("-" * 100)
        passo += 1

    return False


# ============================================================
# EXECUCAO DIRETA DO ANALISADOR SINTATICO
# ============================================================

def main():
    import sys

    if len(sys.argv) < 2:
        print("Uso: python analisador_sintatico.py arquivo.java")
        return

    nome_arquivo = sys.argv[1]

    entrada = testar_integracao(nome_arquivo)

    if entrada is None:
        return

    analisar_sintaticamente(entrada)


if __name__ == "__main__":
    main()
