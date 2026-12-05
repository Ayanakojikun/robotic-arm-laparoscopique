import pytest

from raspberry_pi.controller_logic import (apply_deadzone, changed_joints, clamp,
                                           encode_home, encode_joint, encode_stepper,
                                           encode_stop, home_angles, step_angles)

JOINTS = [
    {"name": "a", "channel": 0, "home": 90, "min": 30, "max": 150, "axis": 0, "invert": False},
    {"name": "b", "channel": 1, "home": 90, "min": 20, "max": 160, "axis": 1, "invert": True},
]


@pytest.mark.parametrize("raw", [0.0, 0.05, -0.1, 0.149, -0.149])
def test_deadzone_supprime_la_derive(raw):
    assert apply_deadzone(raw, 0.15) == 0.0


def test_deadzone_reechelonne_sans_saut():
    assert apply_deadzone(0.15, 0.15) == pytest.approx(0.0)
    assert apply_deadzone(1.0, 0.15) == pytest.approx(1.0)
    assert apply_deadzone(-1.0, 0.15) == pytest.approx(-1.0)
    assert 0.0 < apply_deadzone(0.5, 0.15) < 0.5


def test_deadzone_borne_les_valeurs_hors_plage():
    assert apply_deadzone(1.7, 0.15) == pytest.approx(1.0)


def test_clamp():
    assert clamp(200, 30, 150) == 150
    assert clamp(10, 30, 150) == 30
    assert clamp(90, 30, 150) == 90


def test_au_repos_aucun_mouvement():
    angles = home_angles(JOINTS)
    assert step_angles(angles, [0.1, -0.1], JOINTS, 0.15, 45, 0.02) == angles


def test_axe_a_fond_respecte_la_vitesse():
    new = step_angles([90.0, 90.0], [1.0, 0.0], JOINTS, 0.15, 45, 0.1)
    assert new[0] == pytest.approx(94.5)
    assert new[1] == 90.0


def test_inversion_du_sens():
    new = step_angles([90.0, 90.0], [0.0, 1.0], JOINTS, 0.15, 45, 0.1)
    assert new[1] == pytest.approx(85.5)


def test_butees_logicielles():
    angles = [149.0, 90.0]
    for _ in range(100):
        angles = step_angles(angles, [1.0, 0.0], JOINTS, 0.15, 45, 0.1)
    assert angles[0] == 150


def test_axe_manquant_ignore():
    joints = [dict(JOINTS[0], axis=7)]
    assert step_angles([90.0], [1.0], joints, 0.15, 45, 0.1) == [90.0]


def test_trames():
    assert encode_joint(2, 87.6) == b"J,2,88\n"
    assert encode_stepper(-8) == b"S,-8\n"
    assert encode_home() == b"H\n"
    assert encode_stop() == b"X\n"


def test_seules_les_articulations_modifiees_sont_envoyees():
    frames = changed_joints([90.0, 90.0], [90.2, 95.0], JOINTS)
    assert frames == [b"J,1,95\n"]
