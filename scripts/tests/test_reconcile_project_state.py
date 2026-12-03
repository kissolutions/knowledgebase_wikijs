"""Regression checks for observations and preserved engineering decisions."""
import copy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reconcile_project_state import NS, reconcile
from render_project_dashboard import display_state, progress_donut, render, workflow_cards


MANIFEST = """<project-state xmlns="urn:kis:project-state:0.1" schema-version="0.1"
 revision="R01" generated-at="2026-12-03T00:00:00Z">
 <header><project id="DEMO" name="Synthetic test" charter-source-ref="edr"/>
 <dependencies><core name="knowledgebase_wikijs"/></dependencies></header>
 <sources><file id="edr" name="Engineering Data Register" location="charter.csv" revision="R01"/></sources>
 <workflow><node id="intake" name="Intake" kind="playbook">
 <state basis="declared">Accepted</state><acceptance-ref ref="acceptance"/>
 </node></workflow>
 <acceptances><acceptance id="acceptance" status="Accepted" scope="Intake">
 <evidence source-ref="edr" revision="R01"/></acceptance></acceptances>
 <validations><validation id="check" name="Charter checked" result="passed">
 <evidence source-ref="edr" revision="R01"/></validation></validations>
 </project-state>"""


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name)
        self.charter = self.project / 'charter.csv'
        self.charter.write_text('PROJECT NAME,Synthetic test\nPROJECT SCOPE,Original scope\n')
        self.root = ET.fromstring(MANIFEST)

    def run_check(self, revisions=None):
        return reconcile(self.root, self.project, revisions or {}, '2026-12-03T12:00:00Z')

    def test_baseline_and_no_change_preserve_decisions(self):
        self.run_check({'edr': 'R01'})
        findings, charter, error = self.run_check()
        self.assertEqual(findings, [])
        self.assertIsNone(error)
        self.assertIn('Original scope', render(self.root, charter))
        self.assertNotIn('Original scope', ET.tostring(self.root).decode())
        self.assertEqual(self.root.findtext(f'{NS}workflow/{NS}node/{NS}state'), 'Accepted')
        self.assertEqual(self.root.find(f'{NS}validations/{NS}validation').get('result'), 'passed')

    def test_content_change_flags_review_and_retains_revision_concern(self):
        self.run_check({'edr': 'R01'})
        self.charter.write_text('PROJECT NAME,Synthetic test\nPROJECT SCOPE,New scope\n')
        self.run_check()
        findings, _, _ = self.run_check()
        source = self.root.find(f'{NS}sources/{NS}file')
        self.assertEqual(source.get('revision'), 'R01')
        self.assertTrue(any('confirm the official revision' in item for item in findings))
        self.assertEqual(self.root.find(f'{NS}workflow/{NS}node/{NS}acceptance-ref').get('review-needed'), 'true')
        self.assertEqual(self.root.find(f'{NS}validations/{NS}validation').get('review-needed'), 'true')
        self.run_check({'edr': 'R02'})
        self.assertEqual(self.root.find(f'{NS}acceptances/{NS}acceptance').get('status'), 'Accepted')
        self.assertEqual(self.root.find(f'{NS}workflow/{NS}node/{NS}acceptance-ref').get('review-needed'), 'true')

    def test_missing_source_preserves_last_successful_observation(self):
        self.run_check({'edr': 'R01'})
        before = dict(self.root.find(f'{NS}sources/{NS}file').attrib)
        self.charter.unlink()
        findings, charter, error = self.run_check()
        after = self.root.find(f'{NS}sources/{NS}file')
        self.assertEqual(after.get('sha256'), before['sha256'])
        self.assertEqual(after.get('observed-at'), before['observed-at'])
        self.assertEqual(after.get('availability'), 'unavailable')
        self.assertIsNone(charter)
        self.assertIn('EDR charter unavailable', error)
        self.assertTrue(findings)

    def test_revision_difference_flags_evidence_on_first_observation(self):
        self.run_check({'edr': 'R02'})
        self.assertEqual(self.root.find(f'{NS}validations/{NS}validation').get('review-needed'), 'true')

    def test_edr_workbook_charter_changes_remain_in_excel(self):
        try:
            from openpyxl import Workbook, load_workbook
        except ImportError:
            self.skipTest('openpyxl is required for workbook input')
        workbook = Workbook()
        workbook.active.title = 'Charter'
        workbook.active.append(['PROJECT NAME', 'Synthetic workbook project'])
        workbook.active.append(['PROJECT SCOPE', 'Original workbook scope'])
        path = self.project / 'EDR.xlsx'
        workbook.save(path)
        workbook.close()
        self.root.find(f'{NS}sources/{NS}file').set('location', 'EDR.xlsx')
        self.run_check({'edr': 'R01'})
        workbook = load_workbook(path)
        workbook['Charter']['B2'] = 'Changed workbook scope'
        workbook.save(path)
        workbook.close()
        _, charter, error = self.run_check()
        self.assertIsNone(error)
        self.assertIn('Changed workbook scope', render(self.root, charter))
        self.assertNotIn('Changed workbook scope', ET.tostring(self.root).decode())

    def test_duplicate_ids_and_unknown_revision_fail(self):
        self.root.find(NS + 'sources').append(copy.deepcopy(self.root.find(f'{NS}sources/{NS}file')))
        with self.assertRaises(ValueError):
            self.run_check()
        self.root = ET.fromstring(MANIFEST)
        with self.assertRaises(ValueError):
            self.run_check({'unknown': 'R01'})

    def test_cli_is_repeatable_and_outputs_validate(self):
        manifest = self.project / 'project-state.xml'
        dashboard = self.project / 'project-dashboard.html'
        manifest.write_text(MANIFEST)
        command = [sys.executable, str(Path(__file__).resolve().parents[1] / 'reconcile_project_state.py'),
                   str(manifest), '--revision', 'edr=R01', '--dashboard', str(dashboard)]
        subprocess.run(command, check=True, capture_output=True)
        subprocess.run(command, check=True, capture_output=True)
        self.assertIn('Original scope', dashboard.read_text())
        self.assertFalse(manifest.with_name(manifest.name + '.reconcile.lock').exists())
        try:
            from lxml import etree
        except ImportError:
            return
        schema = Path(__file__).resolve().parents[2] / 'schemas/project-state/project-state-v0.1.xsd'
        etree.XMLSchema(etree.parse(str(schema))).assertValid(etree.parse(str(manifest)))

    def test_lock_blocks_overlapping_run(self):
        manifest = self.project / 'project-state.xml'
        manifest.write_text(MANIFEST)
        lock = manifest.with_name(manifest.name + '.reconcile.lock')
        lock.write_text('')
        result = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] /
                                    'reconcile_project_state.py'), str(manifest)], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(manifest.read_text(), MANIFEST)

    def test_review_and_impact_preserve_progress_and_independent_work(self):
        node = self.root.find(f'{NS}workflow/{NS}node')
        node.find(NS + 'acceptance-ref').set('review-needed', 'true')
        independent = ET.SubElement(self.root.find(NS + 'workflow'), NS + 'node',
                                    {'id': 'independent', 'name': 'Independent', 'kind': 'playbook'})
        ET.SubElement(independent, NS + 'state', {'basis': 'declared'}).text = 'Validated'
        nodes = {'intake': node, 'independent': independent}
        gauge = progress_donut(self.root, nodes)
        self.assertIn('#f1d984', gauge)
        self.assertIn('Needs Review · Previously Accepted', gauge)
        self.assertIn('Independent</strong><small>Validated</small>', gauge)
        self.assertNotIn('Prerequisite pending', gauge)
        self.assertIn('badge review status', workflow_cards(self.root, nodes))
        ET.SubElement(node, NS + 'change', {'status': 'Impacted', 'reason': 'Scope changed'})
        self.assertEqual(display_state(node), 'Impacted')
        self.assertEqual(node.findtext(NS + 'state'), 'Accepted')
        self.assertIn('#eeb17e', progress_donut(self.root, nodes))
        self.assertIn('badge impacted status', workflow_cards(self.root, nodes))


if __name__ == '__main__':
    unittest.main()
