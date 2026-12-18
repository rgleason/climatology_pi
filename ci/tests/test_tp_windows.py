import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('native_tp', Path(__file__).parents[1] / 'tp-windows-package.py')
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)


class WindowsHandoff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        work = self.root / '.windows64/build'
        work.mkdir(parents=True)
        (self.root / 'public-packages').mkdir()
        self.xml = work / 'climatology_pi-test.xml'
        self.xml.write_text('<plugin><target>msvc-64</target><target-version>10</target-version>'
                            '<target-arch>x86_64</target-arch><build-target>msvc</build-target>'
                            '<version>2.0.5.0</version></plugin>')
        for name in ('pkg_version.sh', 'cloudsmith-upload.sh'):
            (work / name).write_text('# test')
        self.name = 'climatology_pi-2.0.5.0-msvc-64-10-x86_64-wx334'
        self.archive = self.root / 'public-packages' / (self.name + '.tar.gz')

    def package(self, extra=()):
        with tarfile.open(self.archive, 'w:gz') as target:
            for entry in ('metadata.xml', 'plugins/climatology_pi.dll', *extra):
                info = tarfile.TarInfo(self.name + '/' + entry)
                info.size = 3
                target.addfile(info, io.BytesIO(b'abc'))

    def test_preserve_library_and_external_xml(self):
        self.package()
        native.prepare(self.root)
        build = self.root / 'build'
        self.assertEqual((build / self.xml.name).read_bytes(), self.xml.read_bytes())
        with tarfile.open(build / self.archive.name) as output:
            self.assertEqual(output.getnames(), [self.name + '/plugins/climatology_pi.dll'])
            self.assertEqual(output.extractfile(output.getmembers()[0]).read(), b'abc')

    def test_reject_second_metadata(self):
        self.package(['other/metadata.xml'])
        with self.assertRaisesRegex(ValueError, 'metadata'):
            native.prepare(self.root)

    def test_reject_compatibility_package(self):
        self.package()
        self.archive.rename(self.archive.with_name(self.archive.name.replace('wx334', 'wx329')))
        with self.assertRaisesRegex(ValueError, 'primary'):
            native.prepare(self.root)
