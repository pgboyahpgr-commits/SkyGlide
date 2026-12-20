"""Guard the Inno Setup launch choice; the hosted installer test covers silent mode."""
from pathlib import Path
import re
import unittest


SETUP = (Path(__file__).resolve().parents[1] / 'windows/setup.iss').read_text(encoding='utf-8')


def entries(name):
    section = re.split(r'^\[.*\]$', SETUP.split(f'[{name}]\n', 1)[1], maxsplit=1, flags=re.M)[0]
    for line in section.splitlines():
        if line.strip() and not line.lstrip().startswith(';'):
            yield dict((key.lower(), value.strip().strip('"')) for key, value in
                       (part.strip().split(':', 1) for part in line.split(';')))


class InstallerLaunchTest(unittest.TestCase):
    def test_finish_opens_the_installed_app_for_the_original_user(self):
        (launch,) = entries('Run')
        self.assertEqual(launch['filename'], r'{app}\SkyGlide.exe')
        self.assertEqual(launch['workingdir'], '{app}')
        self.assertEqual(launch['description'], 'Open SkyGlide')
        self.assertEqual(set(launch['flags'].split()),
                         {'postinstall', 'nowait', 'skipifsilent', 'runasoriginaluser'})
        self.assertNotIn('parameters', launch)
        self.assertIn('PrivilegesRequired=lowest', SETUP.splitlines())

    def test_setup_and_windows_shortcuts_use_the_packaged_app_mark(self):
        self.assertIn('SetupIconFile=skyglide.ico', SETUP.splitlines())
        self.assertIn(r'UninstallDisplayIcon={app}\SkyGlide.exe', SETUP.splitlines())
        shortcuts = [item for item in entries('Icons') if item['name'].endswith(r'\SkyGlide')]
        self.assertEqual({item['name'] for item in shortcuts}, {
            r'{userdesktop}\SkyGlide', r'{userstartup}\SkyGlide', r'{group}\SkyGlide',
        })
        for item in shortcuts:
            self.assertEqual(item['filename'], r'{app}\SkyGlide.exe')
            self.assertEqual(item['iconfilename'], item['filename'])

    def test_only_interactive_installations_request_setup(self):
        flag, = [item for item in entries('Registry') if item['valuename'] == 'ShowSetup']
        self.assertEqual((flag['root'], flag['subkey']), ('HKCU', r'Software\GlideCue'))
        self.assertEqual((flag['valuetype'], flag['valuedata']), ('dword', '1'))
        self.assertEqual(flag['check'], 'not WizardSilent')

    def test_sign_in_remains_a_separate_opt_in(self):
        startup, = [task for task in entries('Tasks') if task['name'] == 'signin']
        self.assertIn('unchecked', startup['flags'].split())
