"""Step schema/renderer checks, including old manifests and stable local joins."""
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from lxml import etree
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render_project_dashboard import NS, render, playbook_detail, progress_donut
from reconcile_project_state import reconcile
ROOT = Path(__file__).resolve().parents[2]
XML = ROOT / 'examples/project-state/step-dispositions.xml'
XSD = ROOT / 'schemas/project-state/project-state-v0.1.xsd'


class StepDispositions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = etree.XMLSchema(etree.parse(str(XSD)))

    def setUp(self):
        self.root = ET.parse(XML).getroot()
        self.node = self.root.find(f'{NS}workflow/{NS}node')

    def valid(self, root):
        return self.schema.validate(etree.fromstring(ET.tostring(root)))

    def test_old_and_new_manifests_validate(self):
        self.schema.assertValid(etree.parse(str(ROOT/'templates/project-dashboard/PROJECT_STATE_MANIFEST_TEMPLATE.xml')))
        self.schema.assertValid(etree.parse(str(ROOT/'examples/project-state/controls-storyboard.xml')))
        self.assertTrue(self.valid(self.root))

    def test_step_states_constrained(self):
        st=self.node.find(f'{NS}steps/{NS}step/{NS}state')
        for name in ['Not Run','In Progress','Needs Review','Verified','Not Applicable']:
            st.text=name;self.assertTrue(self.valid(self.root),name)
        for name in ['Accepted','Running','Done']:
            st.text=name;self.assertFalse(self.valid(self.root),name)

    def test_local_ids_unique_within_parent_only(self):
        steps=self.node.find(NS+'steps')
        ET.SubElement(steps,NS+'step',id='S1')
        self.assertFalse(self.valid(self.root))
        steps.remove(steps[-1])
        other=ET.SubElement(self.root.find(NS+'workflow'),NS+'node',id='parallel',name='Parallel',kind='playbook')
        ET.SubElement(ET.SubElement(other,NS+'steps'),NS+'step',id='S1',active='true')
        self.assertTrue(self.valid(self.root))

    def test_active_parallel_and_short_result(self):
        steps=self.node.findall(f'{NS}steps/{NS}step')
        steps[0].set('active','true');self.assertTrue(self.valid(self.root))
        steps[0].find(NS+'result').text='x'*160;self.assertTrue(self.valid(self.root))
        steps[0].find(NS+'result').text='x'*161;self.assertFalse(self.valid(self.root))

    def test_metadata_reorder_keeps_correct_result(self):
        metadata=[{'id':'S3','title':'Finance'},{'id':'S1','title':'Folder'}]
        html=playbook_detail('',metadata,'',self.node)
        self.assertLess(html.index('S3 · Finance'),html.index('S1 · Folder'))
        self.assertLess(html.index('Financial startup verified'),html.index('Existing folder verified'))
        self.assertIn('Active now',html)
        self.assertIn('What satisfies this step',html)
        self.assertIn('Definition mapping needs review',html)

    def test_missing_metadata_ids_never_use_position(self):
        html=playbook_detail('',[{'title':'New unrelated step'}],'',self.node)
        prefix=html.split('Existing folder verified')[0]
        self.assertIn('Not recorded',prefix)
        self.assertIn('Definition mapping needs review',html)

    def test_duplicate_definition_ids_rejected(self):
        with self.assertRaises(ValueError):
            playbook_detail('',[{'id':'S1'},{'id':'S1'}],'',self.node)

    def test_escaped_short_results(self):
        self.node.find(f'{NS}steps/{NS}step/{NS}result').text='<script>alert(1)</script>'
        html=render(self.root)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;',html)
        self.assertNotIn('<script>alert(1)</script>',html)

    def test_steps_do_not_add_donut_segments(self):
        before=progress_donut(self.root,{'setup':self.node})
        self.node.remove(self.node.find(NS+'steps'))
        self.assertEqual(progress_donut(self.root,{'setup':self.node}),before)

    def test_reconcile_preserves_steps_and_prior_verification(self):
        before=ET.tostring(self.node.find(NS+'steps'))
        with tempfile.TemporaryDirectory() as td:
            reconcile(self.root,Path(td),{},'2026-12-03T12:00:00Z')
        self.assertEqual(ET.tostring(self.node.find(NS+'steps')),before)
        self.assertEqual(self.node.findtext(f'{NS}steps/{NS}step/{NS}state'),'Verified')


if __name__=='__main__':unittest.main()
