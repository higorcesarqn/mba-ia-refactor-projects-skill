"""Controller de Produto — validação e fluxo dos casos de uso de produto."""
from src.errors import NotFoundError, ValidationError
from src.models import produto_model

CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
NOME_MIN = 2
NOME_MAX = 200
CAMPOS_OBRIGATORIOS = (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque"))


def _validar(dados):
    if not dados:
        raise ValidationError("Dados inválidos")
    for campo, rotulo in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ValidationError(f"{rotulo} é obrigatório")

    nome = dados["nome"]
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ValidationError("Nome inválido")
    if not isinstance(preco, (int, float)) or isinstance(preco, bool):
        raise ValidationError("Preço inválido")
    if not isinstance(estoque, int) or isinstance(estoque, bool):
        raise ValidationError("Estoque inválido")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(nome) < NOME_MIN:
        raise ValidationError("Nome muito curto")
    if len(nome) > NOME_MAX:
        raise ValidationError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError(f"Categoria inválida. Válidas: {list(CATEGORIAS_VALIDAS)}")

    return {
        "nome": nome,
        "descricao": dados.get("descricao", ""),
        "preco": preco,
        "estoque": estoque,
        "categoria": categoria,
    }


def _parse_preco(valor, rotulo):
    if valor in (None, ""):
        return None
    try:
        return float(valor)
    except ValueError:
        raise ValidationError(f"{rotulo} inválido")


def listar():
    return produto_model.listar()


def buscar(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise NotFoundError("Produto não encontrado")
    return produto


def pesquisar(termo, categoria, preco_min, preco_max):
    return produto_model.pesquisar(
        termo=termo,
        categoria=categoria,
        preco_min=_parse_preco(preco_min, "preco_min"),
        preco_max=_parse_preco(preco_max, "preco_max"),
    )


def criar(dados):
    return produto_model.inserir(**_validar(dados))


def atualizar(produto_id, dados):
    buscar(produto_id)
    produto_model.atualizar(produto_id, **_validar(dados))


def deletar(produto_id):
    buscar(produto_id)
    produto_model.desativar(produto_id)
