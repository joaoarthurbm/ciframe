
import pytest
import main
from musica import Musica


def criar_musica(id_musica, genero, cifra, popularidade=50):
    return Musica(
        id_artista="artista",
        nome_artista="Artista Teste",
        id_musica=id_musica,
        nome_musica="Música " + id_musica,
        genero=genero,
        popularidade=popularidade,
        seqs_famosas=["0"],
        tom="C",
        cifra=cifra
    )


@pytest.fixture
def catalogo(monkeypatch):
    rock1 = criar_musica("rock1", "Rock", ["C", "G", "Am"])
    rock2 = criar_musica("rock2", "Rock", ["C", "F"])
    pop1 = criar_musica("pop1", "Pop", ["C", "G", "D"])

    musicas = [rock1, rock2, pop1]

    monkeypatch.setattr(main, "generos", ["Rock", "Pop"])
    monkeypatch.setattr(
        main,
        "genero_musicas",
        {
            "Rock": [rock1, rock2],
            "Pop": [pop1]
        }
    )
    monkeypatch.setattr(
        main,
        "musicas",
        {musica.id_unico_musica: musica for musica in musicas}
    )

    return rock1, rock2, pop1


def test_apply_filtro_retorna_apenas_genero_solicitado(catalogo):
    resultado = main.apply_filtro(main.musicas.values(), ["Rock"])

    assert [musica.genero for musica in resultado] == ["Rock", "Rock"]


def test_get_similares_retorna_musicas_com_acordes_em_comum(catalogo):
    resultado = main.get_similares(["C", "G"], ["Rock"])

    ids = [musica["id_musica"] for musica in resultado]

    assert set(ids) == {"rock1", "rock2"}


def test_get_similares_exclui_musica_informada(catalogo):
    rock1, _, _ = catalogo

    resultado = main.get_similares(
        ["C", "G"],
        ["Rock"],
        rock1.id_unico_musica
    )

    ids = [musica["id_musica"] for musica in resultado]

    assert "rock1" not in ids
    assert "rock2" in ids


def test_get_similares_prioriza_maior_intersecao_em_empate(catalogo):
    resultado = main.get_similares(["C", "G"], ["Rock"])

    assert resultado[0]["id_musica"] == "rock1"


def test_get_pagina_retorna_elementos_da_pagina():
    colecao = list(range(250))

    resultado = main.get_pagina(colecao, "2")

    assert resultado == list(range(100, 200))
