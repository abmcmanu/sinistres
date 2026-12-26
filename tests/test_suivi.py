from datetime import datetime, timedelta, timezone

from sinistres.suivi import (
    avis_presente, avis_valide, en_attente, indicateurs, ouvrir_journal,
    piece_recue, preparer_relances,
)

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def journal():
    return ouvrir_journal(":memory:")


def test_temps_de_validation_et_avis_repris():
    base = journal()
    for dossier, secondes, accepte in (("a", 30, True), ("b", 90, False)):
        avis_presente(base, dossier, [], T0)
        avis_valide(base, dossier, accepte, T0 + timedelta(seconds=secondes))
    assert indicateurs(base) == {
        "dossiers_valides": 2, "validation_mediane_s": 60.0, "part_avis_repris": 0.5,
    }


def test_journal_vide():
    assert indicateurs(journal())["validation_mediane_s"] is None


def test_relance_apres_3_jours_et_2_fois_au_plus():
    base = journal()
    avis_presente(base, "a", ["facture_plombier"], T0)
    assert preparer_relances(base, T0 + timedelta(days=2)) == []
    assert "facture du plombier" in preparer_relances(base, T0 + timedelta(days=3))[0]["message"]
    assert preparer_relances(base, T0 + timedelta(days=4)) == []
    assert len(preparer_relances(base, T0 + timedelta(days=6))) == 1
    assert preparer_relances(base, T0 + timedelta(days=30)) == []


def test_pas_de_relance_si_la_piece_est_arrivee():
    base = journal()
    avis_presente(base, "a", ["photo"], T0)
    piece_recue(base, "a", "photo")
    assert preparer_relances(base, T0 + timedelta(days=10)) == []


def test_dossier_non_valide_signale():
    base = journal()
    avis_presente(base, "a", [], T0)
    assert en_attente(base, T0 + timedelta(hours=2)) == []
    assert en_attente(base, T0 + timedelta(days=2)) == ["a"]
