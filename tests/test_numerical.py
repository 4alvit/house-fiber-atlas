"""Independent arithmetic/invariant checks; no original site data required."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from numerical.dc import inclusive_values, loop_resistance, operating_point
from numerical.hydronics import CP, G, MU, PIPES, RHO, collector, hx_draw, section_head, volume_l


class DCModelTests(unittest.TestCase):
    def test_independent_known_operating_point(self):
        result = operating_point(24, 22, 2, {"min": 20, "max": 26})
        self.assertEqual(result["current_a"], 1)
        self.assertEqual(result["switch_voltage_v"], 22)
        self.assertEqual(result["loss_w"], 2)
        self.assertEqual(result["battery_power_w"], 24)
        self.assertAlmostEqual(result["efficiency_fraction"], 22 / 24)

    def test_voltage_collapse_boundary_and_no_real_solution(self):
        limits = {"min": 1, "max": 12}
        boundary = operating_point(12, 18, 2, limits)
        self.assertEqual(boundary["solution_branch"], "collapse boundary")
        self.assertEqual(boundary["switch_voltage_v"], 6)
        impossible = operating_point(12, 19, 2, limits)
        self.assertFalse(impossible["solution_exists"])
        self.assertIsNone(impossible["current_a"])
        self.assertFalse(impossible["input_voltage_valid"])

    def test_lossless_and_unloaded_boundaries(self):
        limits = {"min": 1, "max": 30}
        self.assertEqual(operating_point(24, 12, 0, limits)["loss_w"], 0)
        self.assertEqual(operating_point(24, 0, 2, limits)["current_a"], 0)

    def test_cable_resistance_and_temperature(self):
        resistance = {"reference_ohm_per_m": .01, "reference_temperature_c": 20,
                      "temperature_coefficient_per_c": .004, "connector_loop_ohm": .05}
        self.assertEqual(loop_resistance(10, 20, resistance), (.2, .25))
        self.assertGreater(loop_resistance(10, 40, resistance)[1], .25)

    def test_curve_bounds(self):
        self.assertEqual(inclusive_values(1, 2, .25), [1, 1.25, 1.5, 1.75, 2])
        with self.assertRaises(ValueError):
            inclusive_values(1, 2, .3)


class ThermalModelTests(unittest.TestCase):
    def test_volume_matches_cylinder_geometry(self):
        diameter = PIPES["1/2"]["id_m"]
        self.assertAlmostEqual(volume_l("1/2", 7), math.pi * diameter ** 2 * 7 * 250)

    def test_heat_balance_temperature_bounds_and_reversed_gradient(self):
        heated = collector("1/2", 7, 4.5, 1.3, 32, 18)
        self.assertGreater(heated["outlet_c"], 18)
        self.assertLess(heated["outlet_c"], 32)
        self.assertAlmostEqual(heated["heat_w"], RHO * 1.3 / 60000 * CP * (heated["outlet_c"] - 18))
        cooled = collector("1/2", 7, 4.5, 1.3, 18, 32)
        self.assertAlmostEqual(cooled["heat_w"], -heated["heat_w"])
        self.assertEqual(collector("1/2", 7, 4.5, 1.3, 18, 18)["heat_w"], 0)

    def test_laminar_pressure_matches_poiseuille_equation(self):
        result = section_head("1/2", 7, .1)
        diameter = PIPES["1/2"]["id_m"]
        flow_m3_s = .1 / 60000
        expected = 128 * MU * 7 * flow_m3_s / (math.pi * diameter ** 4 * RHO * G)
        self.assertEqual(result["regime"], "laminar")
        self.assertAlmostEqual(result["head_m"], expected)
        self.assertEqual(section_head("1/2", 7, 0)["head_m"], 0)

    def test_heat_exchanger_limits(self):
        self.assertEqual(hx_draw(35, 12, 2, 0)["preheated_outlet_c"], 12)
        self.assertAlmostEqual(hx_draw(35, 12, 2, 1e8)["preheated_outlet_c"], 35)
        self.assertEqual(hx_draw(12, 35, 2, 100)["heat_w"], 0)


class BoundaryTests(unittest.TestCase):
    def test_existing_driver_import_contract_is_preserved(self):
        import calculate_power
        import analyze_attic_hydronics
        self.assertIs(calculate_power.operating_point, operating_point)
        self.assertIs(calculate_power.loop_resistance, loop_resistance)
        self.assertIs(analyze_attic_hydronics.collector, collector)
        self.assertIs(analyze_attic_hydronics.section_head, section_head)
        self.assertIs(analyze_attic_hydronics.PIPES, PIPES)

    def test_package_namespace_imports(self):
        code = """
import sys
sys.path.insert(0, sys.argv[1])
from scripts import calculate_power, analyze_attic_hydronics
from scripts.numerical.dc import operating_point
from scripts.numerical.hydronics import collector
assert calculate_power.operating_point is operating_point
assert analyze_attic_hydronics.collector is collector
"""
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, "-I", "-B", "-c", code, str(ROOT)],
                           cwd=folder, check=True, capture_output=True, text=True)

    def test_pure_modules_import_without_site_io(self):
        code = """
import os, pathlib, socket, subprocess, sys
from unittest.mock import patch
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
with patch.object(pathlib.Path, 'open', side_effect=AssertionError('filesystem read')), \
     patch.object(socket, 'socket', side_effect=AssertionError('network')), \
     patch.object(subprocess, 'Popen', side_effect=AssertionError('process')):
    import numerical.dc, numerical.hydronics
assert not os.listdir('.')
"""
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, "-I", "-B", "-c", code, str(ROOT / "scripts")],
                           cwd=folder, check=True, capture_output=True, text=True)

    def test_demo_is_independent_and_runs_outside_checkout(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/numerical_demo.py")],
                                    cwd=folder, check=True, capture_output=True, text=True)
            output = json.loads(result.stdout)
            self.assertIs(output["synthetic"], True)
            self.assertEqual(output["dc"]["current_a"], 1)
            self.assertEqual(os.listdir(folder), [])


if __name__ == "__main__":
    unittest.main()
