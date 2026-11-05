"""Modelo único de prompt fixado para o experimento (zero-shot, sem amostras de linhas).

Define a instrução de sistema (dialeto Databricks SQL, catálogo `tcc`, data de referência
30/06/2025 e saída restrita a um único bloco ```sql```) e monta a mensagem do usuário com
o DDL do contexto e a pergunta de negócio.
"""
SISTEMA = (
    "Você é um assistente que escreve consultas SQL para responder a perguntas de negócio.\n"
    "Dialeto: Databricks SQL (Spark SQL). As tabelas estão no catálogo tcc; use os nomes completos "
    "que aparecem no esquema.\n"
    "Considere que hoje é 30/06/2025.\n"
    "Responda apenas com a consulta SQL, em um único bloco de código ```sql```, sem explicações."
)


def montar(esquema: str, pergunta: str) -> tuple[str, str]:
    """Retorna o par (mensagem_sistema, mensagem_usuario) enviado aos modelos."""
    usuario = f"Esquema do banco de dados:\n\n{esquema}\n\nPergunta: {pergunta}"
    return SISTEMA, usuario
