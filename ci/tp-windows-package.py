"""Deliver the host-tested files to TP. Only TP adds final metadata and URLs."""
from pathlib import Path
import shutil
import tarfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def prepare(root):
    native = root / '.windows64/build'
    archive, = (root / 'public-packages').glob('*.tar.gz')
    xml, = native.glob('climatology_pi-*.xml')
    doc = ET.parse(xml)
    labels = [doc.findtext(key, '').strip() for key in
              ('target', 'target-version', 'target-arch', 'build-target', 'version')]
    if labels[:4] != ['msvc-64', '10', 'x86_64', 'msvc'] or not labels[4]:
        raise ValueError(f'Wrong x64 target: {labels}')
    if archive.name != f'climatology_pi-{labels[4]}-msvc-64-10-x86_64-wx334.tar.gz':
        raise ValueError('Expected the matching primary host-tested package')
    build = root / 'build'
    build.mkdir()
    for source in [xml, native / 'pkg_version.sh', native / 'cloudsmith-upload.sh']:
        shutil.copy2(source, build)
    # The host qualification package contains version-specific test metadata in
    # its top directory. TP adds a single metadata.xml at the archive root.
    with tarfile.open(archive) as src, tarfile.open(build / archive.name, 'w:gz') as dst:
        metadata = [m for m in src if Path(m.name).name == 'metadata.xml']
        if len(metadata) != 1 or metadata[0].name != archive.name[:-7] + '/metadata.xml':
            raise ValueError('Unexpected or duplicate native metadata')
        for item in src.getmembers():
            if item is not metadata[0]:
                dst.addfile(item, src.extractfile(item) if item.isfile() else None)


if __name__ == '__main__':
    prepare(ROOT)
