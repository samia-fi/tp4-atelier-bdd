"""Tests personnels pour le bonus de l'étape 7 (Intervention avec SQLAlchemy)."""
import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from depots import DepotORM
from exceptions import MachineInconnue
from modeles import Machine


def test_enregistrer_intervention_orm_ok(machines):
    with DepotORM() as depot:
        depot.ajouter_machines(machines)
        identifiant = depot.enregistrer_intervention("M-02", "2026-10-13", "Sara", 45)
        assert identifiant == 1

        with Session(depot.moteur) as session:
            machine = session.get(Machine, "M-02")
            assert machine.derniere_revision == "2026-10-13"
            assert len(machine.interventions) == 1
            assert machine.interventions[0].technicien == "Sara"


def test_enregistrer_intervention_orm_machine_inconnue(machines):
    with DepotORM() as depot:
        depot.ajouter_machines(machines)
        with pytest.raises(MachineInconnue):
            depot.enregistrer_intervention("M-99", "2026-10-13", "Sara", 45)


def test_enregistrer_intervention_orm_tout_ou_rien(machines):
    with DepotORM() as depot:
        depot.ajouter_machines(machines)
        with pytest.raises(IntegrityError):
            depot.enregistrer_intervention("M-04", "2026-10-14", "Youssef", 0)

        with Session(depot.moteur) as session:
            machine = session.get(Machine, "M-04")
            assert machine.derniere_revision is None
            assert machine.interventions == []
