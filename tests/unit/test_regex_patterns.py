from src.connectors.local.regex_connector import OAB, TELEFONE


class TestOABPattern:
    """Testes para o padrão OAB."""

    def test_oab_classico(self):
        assert OAB.search("12345/SP")

    def test_oab_curto(self):
        assert OAB.search("1234/SP")

    def test_oab_longo(self):
        assert OAB.search("123456/SP")

    def test_oab_todos_estados(self):
        for uf in ["SP", "RJ", "MG", "RS", "PR", "BA", "SC", "PE", "CE", "DF"]:
            assert OAB.search(f"12345/{uf}"), f"Falhou para {uf}"

    def test_oab_com_barra(self):
        assert OAB.search("OAB/SP 123.456")

    def test_oab_com_hifem(self):
        assert OAB.search("OAB-SP 123456")

    def test_oab_com_no(self):
        assert OAB.search("OAB nº 123.456")

    def test_oab_com_no_acento(self):
        assert OAB.search("OAB n° 123.456")

    def test_oab_com_no_grau(self):
        # n.º é raro, mas testamos a variação com º
        assert OAB.search("OAB n° 123.456")

    def test_oab_inscricao(self):
        assert OAB.search("Inscrição OAB/SP nº 12345")

    def test_oab_no_final(self):
        # Caso onde OAB/SP e número estão juntos
        assert OAB.search("Advogado inscrito na OAB/SP nº 12345")

    def test_oab_variacoes(self):
        textos = [
            "OAB/SP 123.456",
            "OAB-SP 123456",
            "OAB nº 123.456",
            "OAB n° 123.456",
            "OAB/DF 12345",
            "12345/SP",
            "Inscrição OAB/RJ nº 99999",
        ]
        for texto in textos:
            assert OAB.search(texto), f"Padrão OAB falhou para: {texto}"

    def test_oab_nao_match_invalidos(self):
        assert not OAB.search("1234")  # muito curto
        assert not OAB.search("ABC/SP")  # sem números


class TestTelefonePattern:
    """Testes para o padrão de telefone."""

    def test_formato_parenteses(self):
        assert TELEFONE.search("(11) 5555-0123")

    def test_formato_sem_parenteses(self):
        assert TELEFONE.search("11 5555-0123")

    def test_formato_com_0(self):
        assert TELEFONE.search("011 5555-0123")

    def test_formato_celular(self):
        assert TELEFONE.search("(11) 99999-9999")

    def test_formato_celular_sem_parenteses(self):
        assert TELEFONE.search("11 99999-9999")

    def test_formato_internacional(self):
        assert TELEFONE.search("+55 (11) 99999-9999")

    def test_formato_internacional_sem_espaco(self):
        assert TELEFONE.search("+55(11)99999-9999")

    def test_formato_com_espaco(self):
        assert TELEFONE.search("(11) 2554 4540")

    def test_formato_fixo_curto(self):
        assert TELEFONE.search("(11) 5555-0123")

    def test_formato_variacoes(self):
        textos = [
            "(11) 5555-0123",
            "011 5555-0123",
            "11 5555-0123",
            "(11) 99999-9999",
            "+55 (11) 99999-9999",
            "+55 11 99999-9999",
            "(21) 3456-7890",
            "(31) 98765-4321",
        ]
        for texto in textos:
            assert TELEFONE.search(texto), f"Padrão telefone falhou para: {texto}"

    def test_telefone_no_texto(self):
        texto = "Entre em contato: (11) 5555-0123 ou (21) 3456-7890"
        matches = TELEFONE.findall(texto)
        assert len(matches) == 2

    def test_telefone_com_ddd(self):
        assert TELEFONE.search("(11) 98765-4321")
        assert TELEFONE.search("(21) 3456-7890")
        assert TELEFONE.search("(31) 98765-4321")
