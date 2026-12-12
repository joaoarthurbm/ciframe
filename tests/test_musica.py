
from musica import Musica


def criar_musica():
    return Musica(
        id_artista="artista1",
        nome_artista="Artista Teste",
        id_musica="musica1",
        nome_musica="Música Teste",
        genero="Rock",
        popularidade=80,
        seqs_famosas=["0"],
        tom="C",
        cifra=["C", "G", "Am", "F", "C"]
    )


def test_identificador_unico():
    musica = criar_musica()

    assert musica.id_unico_musica == "artista1_musica1"


def test_acordes_sem_repeticao():
    musica = criar_musica()

    assert set(musica.acordes) == {"C", "G", "Am", "F"}


def test_url_da_musica():
    musica = criar_musica()

    assert musica.url == "http://www.cifraclub.com.br/artista1/musica1"


def test_representacao_em_string():
    musica = criar_musica()

    assert str(musica) == "artista1_musica1,Rock,80"
