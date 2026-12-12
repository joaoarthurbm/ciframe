
import main


def test_separa_acordes_por_espaco():
    assert main.limpa_cifra(["C G", "Am F"]) == ["C", "G", "Am", "F"]


def test_ignora_linhas_vazias():
    assert main.limpa_cifra(["", "   ", "C G"]) == ["C", "G"]


def test_extrai_acorde_de_linha_de_tablatura():
    assert main.limpa_cifra(["e|---0---", "B|---1---"]) == ["e", "B"]


def test_lista_vazia():
    assert main.limpa_cifra([]) == []
