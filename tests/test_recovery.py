import copy
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from transitops_m import Dispatcher, State


class TestRecovery(unittest.TestCase):
    def test_reset_never_moves_and_resume_preserves_dwell(self):
        d = Dispatcher(); d.tick(8); d.emergency_stop(); d.clear_interlock()
        d.reset_bus('BUS-01'); d.tick(5)
        b = d.buses['BUS-01']
        self.assertEqual((b.state, b.distance, b.dwell_remaining), (State.HOLDING, .2, 3))
        d.resume('BUS-01'); d.tick(3)
        self.assertEqual((b.distance, b.dwell_remaining), (.2, 0))
        d.tick()
        self.assertEqual(b.distance, .225)

    def test_resume_rejections_are_atomic(self):
        for case in ('interlock', 'battery', 'allocation', 'depot'):
            with self.subTest(case=case):
                d = Dispatcher(); b = d.buses['BUS-01']; b.state = State.HOLDING
                if case == 'interlock': d.interlock_fault = True
                if case == 'battery': b.battery = 0
                if case == 'allocation': d.bays['DEPOT-1'].reserved_for = b.id
                if case == 'depot': b.interrupted_state = State.RETURNING
                before = copy.deepcopy(d.snapshot())
                with self.assertRaises(ValueError): d.resume(b.id)
                self.assertEqual(d.snapshot(), before)

    def test_empty_vehicle_cannot_release_occupied_bay(self):
        d = Dispatcher(); d.request_depot('BUS-01'); d.confirm_docked('BUS-01')
        d.buses['BUS-01'].battery = 0
        before = copy.deepcopy(d.snapshot())
        with self.assertRaises(ValueError): d.dispatch('BUS-01')
        self.assertEqual(d.snapshot(), before)

    @unittest.skipUnless(shutil.which('node'), 'Node.js required for browser parity suite')
    def test_actual_browser_model_matches_python_after_each_command(self):
        root = Path(__file__).parent
        fixtures = json.loads((root / 'fixtures/recovery.json').read_text())
        browser = json.loads(subprocess.run(
            ['node', str(root / 'browser_model_runner.cjs')],
            input=json.dumps(fixtures), text=True, capture_output=True, check=True).stdout)
        for fixture, expected in zip(fixtures, browser):
            d = Dispatcher()
            for key, value in fixture.get('bus', {}).items():
                setattr(d.buses['BUS-01'], key, State(value) if key == 'state' else value)
            d.interlock_fault = fixture.get('interlock_fault', False)
            actions = {'stop': d.emergency_stop, 'clear': d.clear_interlock,
                       'reset_sim': d.reset, 'resume': lambda: d.resume('BUS-01'),
                       'reset': lambda: d.reset_bus('BUS-01'),
                       'return': lambda: d.request_depot('BUS-01'),
                       'dock': lambda: d.confirm_docked('BUS-01'),
                       'dispatch': lambda: d.dispatch('BUS-01')}
            for command, result in zip(fixture['commands'], expected):
                with self.subTest(scenario=fixture['name'], command=command, tick=d.tick_no):
                    error = None
                    try:
                        if command['command'] == 'tick': d.tick(command.get('steps', 1))
                        else: actions[command['command']]()
                    except ValueError as failure:
                        error = str(failure)
                    self.assertEqual(json.loads(json.dumps({'error': error, 'state': d.snapshot()})), result)
