"""Static format knowledge: categories, extension labels, credential names, page sizes, keywords."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import spec_taxonomy as T


class TaxonomyTests(unittest.TestCase):
    def test_sixteen_reference_categories_in_order(self):
        self.assertEqual(len(T.CATEGORIES), 16)
        self.assertEqual(T.CATEGORIES[0], 'Documents (text: Word, PDF with text layer, plain text)')
        self.assertEqual(T.CATEGORIES[1], 'Scanned documents (image-only PDF, TIFF)')
        self.assertEqual(T.CATEGORIES[7], 'E-mail messages and mailbox files (incl. per-message metadata)')
        self.assertEqual(T.CATEGORIES[8], 'E-signed document packages (CAdES .p7s / .p7m)')
        self.assertEqual(T.CATEGORIES[11], 'Credential and key files: certificates, key stores, password files (counted, never parsed)')
        self.assertEqual(T.CATEGORIES[-1], 'Other formats')
        self.assertEqual(T.short_category(T.CATEGORIES[11]), 'Credential and key files: certificates, key stores, password files')
        self.assertEqual(T.short_category(T.CATEGORIES[0]), 'Documents')

    def test_categories_by_extension(self):
        cases = {'a.docx': T.DOCUMENTS, 'a.txt': T.DOCUMENTS, 'a.tif': T.SCANNED, 'a.xlsx': T.SPREADSHEETS,
                 'a.pptx': T.PRESENTATIONS, 'a.dwg': T.CAD, 'a.skp': T.CAD, 'a.jpg': T.PHOTOS, 'a.mp4': T.AUDIO_VIDEO,
                 'a.eml': T.EMAIL, 'a.mbox': T.EMAIL, 'a.p7s': T.ESIGNED, 'a.p7m': T.ESIGNED, 'a.rar': T.ARCHIVES,
                 'a.xml': T.STRUCTURED, 'a.bak': T.STRUCTURED, 'a.log': T.SYSTEM, 'a.db': T.SYSTEM, 'a.php': T.SOURCE,
                 'a.ttf': T.SOURCE, 'a.exe': T.PROGRAMS, 'a.bat': T.PROGRAMS, 'a.cdr': T.PHOTOS, 'a.vsdx': T.OTHER, 'noext': T.OTHER}
        for name, category in cases.items():
            with self.subTest(name=name):
                self.assertEqual(T.category_of(name), category)

    def test_engineering_formats_have_their_own_label_and_category(self):
        cad = ['bracket.CATPart', 'frame.CATProduct', 'frame.CATDrawing', 'mill.CATProcess', 'load.CATAnalysis', 'load.CATAnalysisResults',
               'view.cgr', 'frame.3dxml', 'frame.jt', 'part.prt', 'frame.asm', 'frame.drw', 'bracket.SLDPRT', 'frame.SLDASM', 'frame.SLDDRW',
               'load.cwr', 'gear.FCStd', 'gear.FCMacro', 'gear.FCStd1', 'shaft.m3d', 'gearbox.a3d', 'shaft.cdw', 'shaft.frw', 'house.rvt',
               'house.pln', 'scan.e57', 'scan.las', 'mill.pmlprj', 'mill.mcam', 'mill.mcx-9', 'mill.prz', 'load.sim', 'mesh.fem', 'run.cae',
               'heat.mph', 'flow.cas', 'study.wbpj', 'study.wbpz', 'deck.inp', 'deck.cdb', 'deck.nas', 'crash.k', 'mesh.msh', 'run.odb',
               'run.op2', 'run.f06', 'run.frd', 'run.jnl', 'cabinet.zw1', 'cabinet.elk']
        other = ['line.zap17', 'line.zap15_1', 'line.ap20', 'line.s7p', 'press.acd', 'press.L5X', 'press.l5k', 'press.projectarchive',
                 'cell.tnzip', 'cell.tsproj', 'pump.stu', 'pump.xef', 'pump.zef', 'valve.smc2', 'valve.cxp', 'robot.gxw', 'robot.gx3',
                 'robot.apj', 'part.nc', 'part.gcode', 'part.tap', 'part.ngc', 'part.mpf', 'part.nc1', 'part.acm', 'check.dmi',
                 'check.dmis', 'schedule.xer', 'house.rup']
        for names, category in ((cad, T.CAD), (other, T.OTHER), (['logo.cdr', 'texture.spp'], T.PHOTOS)):
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(T.category_of(name), category)
                    self.assertEqual(T.extension_label(name), name.rsplit('.', 1)[1].lower())

    def test_formats_of_release_1_6_0_have_their_own_label_and_category(self):
        """Native CAD of the larger systems, BIM, CAM, CAE, electronics design and automation, and what piles up around them."""
        cases = {
            T.CAD: ['exploded.ipn', 'pipe.f3z', 'sheet.dft', 'old.model', 'body.CATShape', 'cover.easm', 'fixture.x_t', 'fixture.xmt_txt',
                    'gear.stpz', 'tower.ifczip', 'villa.pla', 'door.gsm', 'hall.rte', 'bridge.rf6', 'frame.std', 'job.hm', 'wing.bdf',
                    'part.mechdat', 'body.scdoc', 'cell.rdk', 'board.SchDoc', 'board.PcbDoc', 'board.kicad_pcb', 'amp.kicad_sch',
                    'board.brd', 'top.gtl', 'holes.drl', 'chip.gds', 'cabinet.elp', 'scan.ply', 'scan.xyz', 'site.lgs', 'title.slddrt',
                    'block.sldblk', 'plot.plt'],
            T.OTHER: ['arm.src', 'door.mpr', 'line.zap21', 'line.ap21', 'cell.plcproj', 'panel.mer', 'mill.cnc', 'calc.mcdx'],
            T.STRUCTURED: ['roads.gpkg', 'city.mxd', 'tender.x83', 'tender.d83', 'bus.dbc', 'ecu.arxml', 'base.t02'],
            T.SOURCE: ['pick.lsp', 'core.vhdl', 'core.sv', 'blink.ino', 'rule.ilogicvb'],
            T.PROGRAMS: ['boot.elf', 'fpga.bit', 'image.s19'],
            T.SYSTEM: ['plan.sv$', 'plan.ac$', 'model.3dmbak', 'model.rhl', 'house.skb'],
        }
        for category, names in cases.items():
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(T.category_of(name), category)
                    self.assertEqual(T.extension_label(name), name.rsplit('.', 1)[1].lower())
        self.assertGreater(len(T.CATEGORY_OF_EXTENSION), 2900)
        for name, label in (('plate.lay.3', 'lay'), ('job.mfg.12', 'mfg'), ('loop.dgm.2', 'dgm')):       # further Creo objects
            self.assertEqual(T.extension_label(name), label)
        self.assertLessEqual(T._VERSIONED_FORMATS | T._HDF5_FORMATS, set(T.CATEGORY_OF_EXTENSION))
        for name in ('notes.lab', 'copy.pwd', 'run.res', 'groups.nst', 'title.frm.3', 'notes.sec.1', 'report.rep.2', 'Report.Ted',
                     'Report ACME.acmecorp'):                         # left out on purpose
            self.assertEqual(T.extension_label(name), T.IRREGULAR_EXTENSION)

    def test_every_extension_belongs_to_one_category(self):
        listed = [extension for groups in (T._EXTENSION_GROUPS, T._MORE_FORMATS) for names in groups.values() for extension in names.split()]
        twice = sorted({extension for extension in listed if listed.count(extension) > 1})
        self.assertEqual(twice, ['key'])          # a presentation or a key file: its first bytes decide
        for extension in listed:
            self.assertEqual(extension, extension.lower())
            self.assertIsNone(T._VOLUME_LABEL.fullmatch(extension), extension)

    def test_creo_versions_and_fluent_hdf5_files_count_as_their_format(self):
        for name, label, category in [('bracket.prt.12', 'prt', T.CAD), ('Frame.ASM.3', 'asm', T.CAD), ('frame.drw.1', 'drw', T.CAD),
                                      ('wing.cas.h5', 'cas', T.CAD), ('wing.msh.h5', 'msh', T.CAD), ('C:\\models\\pump.prt.7', 'prt', T.CAD)]:
            with self.subTest(name=name):
                self.assertEqual(T.raw_extension(name), label)
                self.assertEqual(T.extension_label(name), label)
                self.assertEqual(T.category_of(name), category)
        for name, raw in [('wing.dat.h5', 'h5'), ('model.h5', 'h5'), ('report.pdf.2', '2'), ('notes.12', '12'), ('backup.zip.001', '001'),
                          ('wing.cas.gz', 'gz'), ('scan.prt.v2', 'v2'), ('x.prt.2.3', '3'), ('.prt.12', '12')]:
            with self.subTest(name=name):
                self.assertEqual(T.raw_extension(name), raw)
        self.assertEqual(T.extension_label('wing.dat.h5'), T.IRREGULAR_EXTENSION)
        self.assertEqual(T.extension_label('backup.zip.001', multipart_part=True), '001')

    def test_pdf_depends_on_text_layer_and_json_csv_in_a_mailbox_are_mail(self):
        self.assertEqual(T.category_of('a.pdf', pdf_scanned=False), T.DOCUMENTS)
        self.assertEqual(T.category_of('a.pdf', pdf_scanned=True), T.SCANNED)
        self.assertEqual(T.category_of('m.json'), T.STRUCTURED)
        self.assertEqual(T.category_of('m.json', mail_metadata=True), T.EMAIL)
        self.assertEqual(T.category_of('m.csv', mail_metadata=True), T.EMAIL)
        self.assertEqual(T.category_of('table.csv'), T.SPREADSHEETS)
        self.assertEqual(T.category_of('~$draft.docx'), T.SYSTEM)

    def test_credential_files_by_name_and_extension_only(self):
        for name in ['server.p12', 'cert.pfx', 'id.pem', 'x.key', 'x.keystore', 'x.jks', 'db.kdbx',
                     'Passwords 2020.xlsx', 'parola cont.docx', 'Parolă.txt', 'my_credentials.pdf', 'PASSWORD.doc']:
            with self.subTest(name=name):
                self.assertTrue(T.is_credential_name(name))
                self.assertEqual(T.category_of(name), T.CREDENTIALS)
        for name in ['report.pdf', 'passport scan.jpg', 'compass.dwg', 'plan.docx', 'bypass design.pdf']:
            with self.subTest(name=name):
                self.assertFalse(T.is_credential_name(name))

    def test_a_path_is_sensitive_when_any_component_is_hidden_or_credential_like(self):
        sensitive = [['home', '.ssh', 'known_hosts'], ['a', 'id_ed25519'], ['service-account.json'], ['oauth_client.json'], ['token.txt'],
                     ['tokens.json'], ['api_key.txt'], ['API-Key backup.txt'], ['private_key.txt'], ['My Passwords', 'list.txt'],
                     ['ACME Credentials', 'x.txt'], ['x.gpg'], ['x.PGP'], ['vpn', 'office.ovpn'], ['.env'], ['a', 'x.pem'],
                     ['secrets', 'readme.txt'], ['passwort.txt']]
        for parts in sensitive:
            with self.subTest(parts=parts):
                self.assertTrue(T.is_sensitive_path(parts))
        for parts in [['docs', 'report.pdf'], ['passport scan.jpg'], ['compass', 'a.dwg'], ['.', 'a.txt'], ['', 'a.txt'], ['therapy keys.txt'],
                      ['api documentation.pdf'], ['private notes', 'a.txt']]:
            with self.subTest(parts=parts):
                self.assertFalse(T.is_sensitive_path(parts))

    def test_extension_labels(self):
        self.assertEqual(T.extension_label('a.PDF'), 'pdf')
        self.assertEqual(T.extension_label('README'), '(no extension)')
        self.assertEqual(T.extension_label('Report v2. final draft'), '(other / irregular extension)')
        self.assertEqual(T.extension_label('x.abcdefghij'), '(other / irregular extension)')
        self.assertEqual(T.extension_label('x.12345'), '(other / irregular extension)')
        self.assertEqual(T.extension_label('x.001', multipart_part=True), '001')
        self.assertEqual(T.extension_label('x.001'), '(other / irregular extension)')

    def test_only_known_formats_are_ever_written_as_extensions(self):
        for name in ['J.Smith', 'Report ACME.acmecorp', 'john.doe@acme.corp', 'Quarterly.zebracli', 'a.qqz', 'x.r01', 'archive.z01']:
            with self.subTest(name=name):
                self.assertEqual(T.extension_label(name), T.IRREGULAR_EXTENSION)
        for name, label in [('a.DWG', 'dwg'), ('a.p12', 'p12'), ('a.mbox', 'mbox'), ('a.7z', '7z')]:
            self.assertEqual(T.extension_label(name), label)
        self.assertEqual(T.extension_label('x.r01', multipart_part=True), 'r01')
        self.assertEqual(T.extension_label('x.z12', multipart_part=True), 'z12')
        self.assertEqual(T.extension_label('x.Smith', multipart_part=True), T.IRREGULAR_EXTENSION)
        self.assertEqual(T.label_of_extension('bob miller backup 2020'), T.IRREGULAR_EXTENSION)
        self.assertEqual(T.label_of_extension(''), T.NO_EXTENSION)

    def test_the_label_allowlist(self):
        for label in ['pdf', 'dwg', '(no extension)', '(other / irregular extension)', '001', 'r01', 'z99']:
            self.assertTrue(T.is_extension_label(label), label)
        for label in ['smith', 'PDF', '.pdf', '', 'pdf ', '(other)', '0001', 'r1', None, 5, ['pdf']]:
            self.assertFalse(T.is_extension_label(label), label)

    def test_declared_labels_are_short_and_are_not_addresses_or_links(self):
        for label in ['Mailbox 1 (owner, Gmail)', 'x' * 60, 'tender documents']:
            self.assertTrue(T.is_short_label(label), label)
        for label in ['', '   ', 'x' * 61, 'owner@example.test', 'https://example.test', 'a\nb', None, 3]:
            self.assertFalse(T.is_short_label(label), label)

    def test_page_size_classes_with_three_percent_tolerance_in_either_orientation(self):
        mm = 72 / 25.4
        self.assertEqual(T.size_class(210 * mm, 297 * mm)[:2], ('A4', 'A4'))
        self.assertEqual(T.size_class(297 * mm, 210 * mm)[:2], ('A4', 'A4'))
        self.assertEqual(T.size_class(420 * mm * 1.02, 297 * mm * 0.98)[0], 'A3')
        self.assertEqual(T.size_class(594 * mm, 841 * mm)[0], 'A1')
        self.assertEqual(T.size_class(841 * mm, 1189 * mm)[0], 'A0')
        self.assertEqual(T.size_class(215.9 * mm, 279.4 * mm)[1], 'US Letter / Legal / Tabloid')
        self.assertEqual(T.size_class(279.4 * mm, 431.8 * mm)[1], 'US Letter / Legal / Tabloid')
        name, label, larger = T.size_class(300 * mm, 900 * mm)
        self.assertEqual((label, larger), ('other / custom size', True))
        name, label, larger = T.size_class(100 * mm, 150 * mm)
        self.assertEqual((label, larger), ('other / custom size', False))
        self.assertTrue(T.size_class(297 * mm, 420 * mm)[2])
        self.assertFalse(T.size_class(210 * mm, 297 * mm)[2])

    def test_keywords_ignore_case_and_diacritics_and_prefer_whole_tokens(self):
        self.assertTrue(T.matches_any(['studii și avize'], 'STUDII SI AVIZE/plan.pdf'))
        self.assertTrue(T.matches_any(['contract'], 'Contractul semnat.pdf'))   # long keyword, token prefix
        self.assertFalse(T.matches_any(['pt'], 'Receipt_final.pdf'))            # short keyword, whole token only
        self.assertTrue(T.matches_any(['pt'], 'pt faza.pdf'))
        self.assertTrue(T.matches_any(['bill of quantities'], 'x/Bill_of_Quantities_final.xlsx'))
        self.assertFalse(T.matches_any(['bill of quantities'], 'quantities bill.xlsx'))

    def test_default_thresholds_and_number_formats(self):
        self.assertEqual(T.default_thresholds(7), [4, 5, 6])
        self.assertEqual(T.default_thresholds(9), [5, 6, 7])
        self.assertEqual(T.default_thresholds(4), [2, 3, 4])
        self.assertEqual(T.default_thresholds(5), [3, 4, 5])

    def test_default_thresholds_never_exceed_the_number_of_stages(self):
        for stages in range(1, 12):
            with self.subTest(stages=stages):
                thresholds = T.default_thresholds(stages)
                self.assertTrue(thresholds)
                self.assertTrue(all(1 <= k <= stages for k in thresholds), thresholds)
                self.assertEqual(thresholds, sorted(set(thresholds)))
        self.assertEqual(T.default_thresholds(1), [1])
        self.assertEqual(T.default_thresholds(2), [1, 2])
        self.assertEqual(T.default_thresholds(3), [2, 3])
        self.assertEqual(T.count(1234567), '1,234,567')
        self.assertEqual(T.gigabytes(290.33e9), '290.33')
        self.assertEqual(T.gigabytes(12.3456e9, 3), '12.346')
        self.assertEqual(T.size_text(5.4e9), '5.4 GB')
        self.assertEqual(T.size_text(24.4e6), '24.4 MB')
        self.assertEqual(T.size_text(2500), '2.5 KB')
        self.assertEqual(T.round_to(10850, 100), 10900)
        self.assertEqual(T.round_to(25, 10), 30)
        self.assertEqual(T.year_range(2016, 2026), '2016-2026')
        self.assertEqual(T.year_range(2026, 2026), '2026')


if __name__ == '__main__':
    unittest.main()


class BusinessNamesAndFormatsTests(unittest.TestCase):
    def test_business_folders_are_not_credential_folders(self):
        for parts in [('Accounts',), ('Accounts Payable',), ('Tokens of Appreciation',), ('Secretariat',),
                      ('Comparole',), ('PWD Public Works',), ('grid.asc',)]:
            self.assertFalse(T.is_sensitive_path(parts), parts)

    def test_credential_folders_and_files_stay_sensitive(self):
        for parts in [('My Passwords',), ('ACME Credentials',), ('.ssh', 'id_rsa'), ('api_key.txt',),
                      ('service-account.json',), ('tokens.json',), ('Parole',), ('parola.txt',)]:
            self.assertTrue(T.is_sensitive_path(parts), parts)

    def test_common_business_and_engineering_formats_are_known(self):
        expected = {'vsdx': T.OTHER, 'mpp': T.OTHER, 'psd': T.PHOTOS, 'emf': T.PHOTOS, 'shp': T.CAD,
                    'kmz': T.STRUCTURED, 'asc': T.STRUCTURED, 'oft': T.EMAIL, 'xlam': T.SPREADSHEETS,
                    'potx': T.PRESENTATIONS, 'dotm': T.DOCUMENTS, 'epub': T.DOCUMENTS}
        for extension, category in expected.items():
            self.assertEqual(T.CATEGORY_OF_EXTENSION.get(extension), category, extension)
        self.assertNotIn('zebracli', T.CATEGORY_OF_EXTENSION)
