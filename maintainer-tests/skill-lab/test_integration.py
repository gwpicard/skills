"""Packaging invariants; behavioral quality is assessed separately."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / 'plugins/skill-lab/skills/skill-lab'


class IntegrationTests(unittest.TestCase):
    def test_registered_once_experimentally(self):
        manifest = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        locations = [p['name'] for p in manifest['plugins']
                     if p.get('source') == './plugins/skill-lab']
        self.assertEqual(locations, ['skill-lab'])

    def test_local_resources_resolve(self):
        for path in [SKILL / 'SKILL.md', *sorted((SKILL / 'references').glob('*.md'))]:
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                if '://' not in link and not link.startswith('#'):
                    self.assertTrue((path.parent / link.split('#')[0]).is_file(), (path, link))

    def test_legacy_installations_preserved(self):
        manifest = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        stable = next(p for p in manifest['plugins'] if p['name'] == 'gwp-skills')
        self.assertIn('./skills/skill-authoring', stable['skills'])
        for name in ['skill-authoring', 'evals', 'make-prompt', 'be-bitter']:
            self.assertTrue((ROOT / 'skills' / name / 'SKILL.md').is_file())

    def test_legacy_sources_recoverable_without_active_duplicates(self):
        import tarfile
        archive = ROOT / 'maintainer-tests/skill-lab/history/legacy-sources.tar.gz'
        with tarfile.open(archive) as source:
            self.assertIn('skills/eval-skill/SKILL.md', source.getnames())
            self.assertIn('skills/skill-ops/SKILL.md', source.getnames())
        for name in ['eval-skill', 'skill-ops', 'skill-lab']:
            self.assertFalse((ROOT / 'skills' / name).exists())
        self.assertIn('disable-model-invocation: true', (ROOT / 'skills/skill-authoring/SKILL.md').read_text())

    def test_manifest_versions_agree(self):
        base = ROOT / 'plugins/skill-lab'
        docs = [json.loads((base / p).read_text()) for p in
                ['plugin.json', '.claude-plugin/plugin.json', 'agent-plugin/plugin.json']]
        self.assertEqual({d['name'] for d in docs}, {'skill-lab'})
        self.assertEqual({d['version'] for d in docs}, {'0.1.0'})

    def test_entry_stays_small(self):
        # A maintenance budget, not evidence that short instructions work better.
        text = (SKILL / 'SKILL.md').read_text().split('---', 2)[2]
        self.assertLessEqual(len(text.split()), 1000)


if __name__ == '__main__':
    unittest.main()
