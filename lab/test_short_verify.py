"""Regressão da integração do app. Sem rede, navegador ou chave."""
import unittest

from lab.short_verify import verify


class ShortVerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()
        cls.cases = cls.report["cases"]

    def test_segundos_e_local(self):
        for case in ("dry", "before_eta", "wrong_place"):
            self.assertFalse(self.cases[case]["warned"], case)
        for case in ("at_eta", "boundary", "hail", "second"):
            self.assertTrue(self.cases[case]["warned"], case)
        self.assertEqual(self.cases["at_eta"]["risk_count"], 1)

    def test_mesma_coordenada_em_duas_passagens(self):
        loop = self.cases["loop"]
        self.assertEqual(loop["risk_count"], 1)
        self.assertEqual(loop["pages"], 3)
        self.assertTrue(loop["dry"])  # ida seca, volta com alerta

    def test_sem_dados_nao_afirma_tempo_seco(self):
        for case in ("empty", "bad_zone", "page_error", "capped", "overlap"):
            self.assertTrue(self.cases[case]["gaps"], case)
            self.assertFalse(self.cases[case]["dry"], case)

    def test_paginas_e_bloqueios(self):
        for case in ("hidden", "disabled", "no_gps", "no_map", "capped"):
            self.assertEqual(self.cases[case]["pages"], 0, case)
        for name, result in self.cases.items():
            self.assertFalse(result["invalid_request"], name)
            self.assertEqual(result["billed_counter"], 4500 if name == "capped" else result["pages"])
        self.assertEqual(self.cases["second"]["pages"], 8)

    def test_reconsulta_e_expiracao(self):
        row = self.cases["at_eta"]
        self.assertEqual((row["pages"], row["before_due"], row["at_due"]), (4, 4, 8))
        self.assertFalse(row["stale"])

    def test_varredura(self):
        for row in self.report["sweep"]:
            self.assertEqual(row["scenarios"], 61 - row["duration_min"])
            self.assertEqual(row["initial"], len(row["initial_starts_min"]))
            self.assertLessEqual(row["initial"], row["with_refresh"])
            self.assertLessEqual(row["with_refresh"], row["scenarios"])
            self.assertGreater(row["initial"], 0)


if __name__ == "__main__":
    unittest.main()
