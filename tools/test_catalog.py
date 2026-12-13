#!/usr/bin/env python3
"""Self-test of tools/catalog.py on a temporary catalog (no network, no gh)."""
import json
import struct
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402


def png(w, h):
    raw = b''.join(b'\x00' + b'\x80' * (w * 3) for _ in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        catalog.ROOT, catalog.INDEX = root, root / 'index.json'
        pkg = root / 'materials' / 'demo-mats'
        (pkg / 'files' / 'textures').mkdir(parents=True)
        (pkg / 'files' / 'textures' / 'a.png').write_bytes(png(4, 4))
        (pkg / 'files' / 'materials.json').write_text('{"demo_a": {"baseColor": [1,1,1,1]}}')
        (pkg / 'README.md').write_text('# demo')
        (pkg / 'preview.png').write_bytes(png(800, 450))
        m = {'schema': 1, 'id': 'demo-mats', 'version': '1.0.0', 'kind': 'content', 'category': 'materials',
             'title': 'Demo', 'title-ru': 'Демо', 'summary': 's', 'summary-ru': 'с', 'license': 'MIT',
             'minEngine': '2.2.0', 'install': {'mount': 'materials/demo',
                                               'mergeJson': [{'from': 'materials.json', 'into': 'materials.json'}]}}
        (pkg / catalog.MANIFEST).write_text(json.dumps(m))
        errors = catalog.check_all()
        assert errors == [], errors

        a = catalog.build_zip(pkg, m, root / 'out1')
        b = catalog.build_zip(pkg, m, root / 'out2')
        assert a.read_bytes() == b.read_bytes(), 'archives must be reproducible'
        stats = catalog.verify_archive(a, m)
        assert stats['files'] == 3, stats  # payload x2 + README

        # official packages: only AIVERSE as author, only from the owner's pull requests
        import os
        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, official=True)))
        assert any('authors' in e for e in catalog.check_all())
        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, official=True, authors=['AIVERSE'])))
        own = lambda: [e for e in catalog.check_all() if 'top-level' not in e]
        assert own() == []
        os.environ.update(CATALOG_PR_AUTHOR='someone', CATALOG_OWNER='chromealex')
        assert any('owner' in e for e in catalog.check_all())
        os.environ['CATALOG_PR_AUTHOR'] = 'ChromeAlex'
        assert own() == []
        del os.environ['CATALOG_PR_AUTHOR'], os.environ['CATALOG_OWNER']
        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, **{'title-xx': 'x'})))
        assert any('translations' in e for e in catalog.check_all())
        (pkg / catalog.MANIFEST).write_text(json.dumps(m))

        bad = dict(m, category='textures', license='GPL-3.0', extra=1)
        (pkg / catalog.MANIFEST).write_text(json.dumps(bad))
        errors = catalog.check_all()
        assert any('unknown field' in e for e in errors), errors
        bad.pop('extra')
        (pkg / catalog.MANIFEST).write_text(json.dumps(bad))
        errors = catalog.check_all()
        assert any('category' in e for e in errors) and any('license' in e for e in errors), errors
        (pkg / catalog.MANIFEST).write_text(json.dumps(m))

        info = {'url': 'https://x/demo.zip', 'sha256': catalog.sha256_file(a), 'size': a.stat().st_size,
                'minEngine': '2.2.0', **stats}
        index = catalog.write_index({'demo-mats': info})
        assert index['schema'] == 2 and index['packages'] == [{'id': 'demo-mats', 'category': 'materials',
                                                               'path': 'materials/demo-mats'}], index
        assert index['categories'][1] == {'id': 'materials', 'title': 'Materials', 'title-ru': 'Материалы'}
        e = json.loads((pkg / catalog.VERSIONS).read_text())
        assert e['latest'] == '1.0.0' and e['versions']['1.0.0']['sha256'] == info['sha256']
        assert e['previews'][0].endswith('/preview.png')

        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, official=True, authors=['AIVERSE'])))
        assert catalog.write_index({})['packages'][0].get('official') is True
        (pkg / catalog.MANIFEST).write_text(json.dumps(m))
        catalog.write_index({})
        # a published version is immutable and versions only go up
        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, version='0.9.0')))
        assert any('older' in x for x in catalog.check_all())
        (pkg / catalog.MANIFEST).write_text(json.dumps(dict(m, archive={'url': 'https://x', 'sha256': 'f' * 64, 'size': 1})))
        errs = catalog.check_all()
        assert any('either files/' in x for x in errs), errs
        # accept: a pull request's files/ become an archive; the package reaches main without them
        (pkg / catalog.MANIFEST).write_text(json.dumps(m))
        pr = root.parent / (root.name + '-pr')
        import shutil
        shutil.copytree(root / 'materials', pr / 'materials')
        newpkg = pr / 'materials' / 'demo-more'
        shutil.copytree(pkg, newpkg)
        (newpkg / catalog.VERSIONS).unlink()
        (newpkg / catalog.MANIFEST).write_text(json.dumps(dict(m, id='demo-more', install={'mount': 'materials/more'})))
        done = catalog.accept(pr, '7', dry_run=True)
        assert done and done[0].startswith('demo-more@1.0.0'), done
        got = root / 'materials' / 'demo-more'
        assert not (got / 'files').exists() and (got / 'README.md').is_file()
        acc = json.loads((got / catalog.MANIFEST).read_text())
        assert acc['archive']['url'].endswith('/demo-more@1.0.0/demo-more-1.0.0.zip'), acc
        assert [e for e in catalog.check_all() if 'top-level' not in e] == []
        shutil.rmtree(pr)
        # A native Studio plugin points at its own releases. It never
        # enters the package archive pipeline or changes template counts.
        plugin = root / 'plugins' / 'demo-plugin' / 'plugin.json'
        plugin.parent.mkdir(parents=True)
        listing = dict(schema=1, id='demo-plugin', title='Demo', summary={'en': 'Sample'},
                       repository='https://github.com/owner/plugin', status='development',
                       builds=[], requires=[])
        catalog.write_json(plugin, listing)
        assert catalog.studio_plugins() == [listing]
        listing.update(status='released', builds=[dict(platform='macOS', target='darwin-arm64',
                       archive='Demo.zip', size=1024, sha256='0'*64, version='1.0.0')])
        catalog.write_json(plugin, listing)
        indexed = catalog.write_index({})
        assert indexed['plugins'][0]['builds'][0]['url'] == 'https://github.com/owner/plugin/releases/download/v1.0.0/Demo.zip'
        assert all(p['id'] != listing['id'] for p in indexed['packages'])
        for patch in (dict(requires=['demo-plugin']), dict(requires=['missing']),
                      dict(repository='https://other.example/a/b'), dict(builds=[]),
                      dict(builds=[dict(listing['builds'][0], archive='../test.zip')]),
                      dict(logo='https://raw.githubusercontent.com/other/plugin/v1.0.0/logo.svg'),
                      dict(logo='http://raw.githubusercontent.com/owner/plugin/v1.0.0/logo.svg'),
                      dict(logo='https://raw.githubusercontent.com/owner/plugin/v1.0.0/logo.gif'),
                      dict(logo='https://raw.githubusercontent.com/owner/plugin/v1.0.0/logo.svg?x=.png'),
                      dict(logo='https://raw.githubusercontent.com/owner/plugin/v1.0.0/logo.svg#.png'),
                      dict(logo='https://raw.githubusercontent.com/owner/plugin/v1.0.0/../x/logo.svg'),
                      dict(logo='https://raw.githubusercontent.com@evil.example/owner/plugin/v1/logo.svg'),
                      dict(logo='https://github.com/owner/plugin/blob/v1.0.0/logo.svg'),
                      dict(logo=['https://raw.githubusercontent.com/owner/plugin/v1.0.0/logo.svg']),
                      {'logo-dark': 'https://raw.githubusercontent.com/owner/plugin/v1.0.0/logo-dark.svg'}):
            catalog.write_json(plugin, dict(listing, **patch))
            assert any('plugin' in e.lower() and 'top-level' not in e for e in catalog.check_all()), patch
        # Optional logo in the plugin's own repository, light and dark variants, carried into the index.
        logos = {'logo': 'https://raw.githubusercontent.com/owner/Plugin/v1.0.0/docs/brand/icon-on-light.svg',
                 'logo-dark': 'https://raw.githubusercontent.com/owner/plugin/0123abc/docs/brand/icon-on-dark.png'}
        catalog.write_json(plugin, dict(listing, **logos))
        assert [e for e in catalog.check_all() if 'top-level' not in e] == []
        indexed = catalog.write_index({})
        assert {k: indexed['plugins'][0][k] for k in logos} == logos
        # Author signatures live next to the listing and are copied into matching builds of the index.
        catalog.write_json(plugin, listing)
        sig = 'A' * 86 + '=='
        signatures = plugin.parent / 'signatures.json'
        build = listing['builds'][0]
        catalog.write_json(signatures, {'schema': 1, 'builds': [
            {k: build[k] for k in catalog.SIGNED_FIELDS} | {'signature': sig},
            dict({k: build[k] for k in catalog.SIGNED_FIELDS}, version='0.9.0', signature=sig)]})
        assert [e for e in catalog.check_all() if 'top-level' not in e] == []
        assert catalog.write_index({})['plugins'][0]['builds'][0]['signature'] == sig
        # A new archive (other digest) keeps no signature; the index is regenerated without it.
        catalog.write_json(plugin, dict(listing, builds=[dict(build, sha256='1' * 64)]))
        assert 'signature' not in catalog.write_index({})['plugins'][0]['builds'][0]
        catalog.write_json(plugin, listing)
        for bad in ({'schema': 1, 'builds': [{'signature': 'short'}]}, {'schema': 2, 'builds': []}, []):
            catalog.write_json(signatures, bad)
            assert any('signatures.json' in e for e in catalog.check_all()), bad
        signatures.unlink()
        catalog.write_json(plugin, dict(listing, builds=[dict(build, signature=sig)]))
        assert any('signature' in e for e in catalog.check_all())
        plugin.unlink()

        # Asset packs: typed provides, items present in files/, read-only mount content/packs/<id>
        pack = root / 'characters' / 'demo-cast'
        (pack / 'files' / 'looks').mkdir(parents=True)
        (pack / 'files' / 'characters' / 'ann').mkdir(parents=True)
        (pack / 'files' / 'looks' / 'ann.json').write_text('{"version": 1, "skin": {}}')
        (pack / 'files' / 'characters' / 'ann' / 'model.glb').write_bytes(b'glTF')
        (pack / 'files' / 'characters' / 'ann' / 'appearance.json').write_text('{}')
        (pack / 'README.md').write_text('# cast')
        (pack / 'preview.png').write_bytes(png(800, 450))
        cast = dict(m, id='demo-cast', category='characters', license='CC0-1.0', install={'mount': 'content/packs/demo-cast'},
                    provides={'looks': [{'id': 'ann', 'title': 'Ann', 'title-ru': 'Анна'}],
                              'characters': [{'id': 'ann', 'title': 'Ann', 'look': 'ann'}]})
        packerr = lambda: [e for e in catalog.check_all() if 'demo-cast' in e]
        catalog.write_json(pack / catalog.MANIFEST, cast)
        assert packerr() == [], packerr()
        for patch in (dict(install={'mount': 'models/cast'}),
                      dict(install={'mount': 'content/packs/demo-cast', 'mergeJson': [{'from': 'a', 'into': 'b'}]}),
                      dict(provides={}), dict(provides={'gadgets': [{'id': 'x', 'title': 'X'}]}),
                      dict(provides={'looks': [{'id': 'Bad Id', 'title': 'X'}]}),
                      dict(provides={'looks': [{'id': 'bob', 'title': 'Bob'}]}),
                      dict(provides={'looks': [{'id': 'ann', 'title': 'Ann', 'colour': 1}]}),
                      dict(provides={'characters': [{'id': 'ann', 'title': 'Ann', 'look': 'nobody'}]}),
                      dict(kind='source')):
            catalog.write_json(pack / catalog.MANIFEST, dict(cast, **patch))
            assert packerr(), patch
        catalog.write_json(pack / catalog.MANIFEST, cast)
        (pack / 'files' / 'run.sh').write_text('echo')
        assert any('executables' in e for e in packerr())
        (pack / 'files' / 'run.sh').unlink()
        (pack / 'files' / 'looks' / 'ann.json').write_text('{"texture": "../../secret.png"}')
        assert any('inside the project' in e for e in packerr())
        (pack / 'files' / 'looks' / 'ann.json').write_text('{"version": 1}')
        # scenes: the map document needs size and entities
        scene = root / 'scenes' / 'demo-scenes'
        (scene / 'files' / 'scenes' / 'glade').mkdir(parents=True)
        (scene / 'files' / 'scenes' / 'glade' / 'map.json').write_text('{"name": "Glade"}')
        (scene / 'README.md').write_text('# scenes')
        (scene / 'preview.png').write_bytes(png(800, 450))
        catalog.write_json(scene / catalog.MANIFEST, dict(m, id='demo-scenes', category='scenes',
                           install={'mount': 'content/packs/demo-scenes'},
                           provides={'scenes': [{'id': 'glade', 'title': 'Glade'}]}))
        assert any('needs "size"' in e for e in catalog.check_all())
        (scene / 'files' / 'scenes' / 'glade' / 'map.json').write_text('{"name": "Glade", "size": [8, 8], "entities": []}')
        assert [e for e in catalog.check_all() if 'demo-' in e and 'top-level' not in e] == []
        z = catalog.build_zip(pack, cast, root / 'out3')
        info = {'url': 'https://x/c.zip', 'sha256': catalog.sha256_file(z), 'size': z.stat().st_size, 'minEngine': '2.2.0'}
        rows = {r['id']: r for r in catalog.write_index({'demo-cast': info})['packages']}
        assert rows['demo-cast']['counts'] == {'characters': 1, 'looks': 1}, rows['demo-cast']
        assert 'counts' not in rows['demo-mats']
    print('catalog self-test: ok')


if __name__ == '__main__':
    main()
