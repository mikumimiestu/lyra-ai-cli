"""Amagi Connect: batas folder, file rahasia, dan asal permintaan."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connect  # noqa: E402


class ConnectSafety(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.root = os.path.realpath(self.dir)
        with open(os.path.join(self.root, 'a.txt'), 'w') as handle:
            handle.write('halo')
        with open(os.path.join(self.root, '.env'), 'w') as handle:
            handle.write('RAHASIA=1')
        self._roots = connect._allowed_roots
        connect._allowed_roots = lambda: [self.root]

    def tearDown(self):
        connect._allowed_roots = self._roots

    def test_reads_inside_root(self):
        self.assertEqual(connect.read_text(connect._root(self.root), 'a.txt'), 'halo')

    def test_refuses_escape_and_secrets(self):
        root = connect._root(self.root)
        for path in ('../etc/passwd', '/etc/passwd', '.env', 'node_modules/../.env', 'id_rsa'):
            with self.assertRaises(connect.Refused, msg=path):
                connect._inside(root, path)

    def test_refuses_unknown_root(self):
        with self.assertRaises(connect.Refused):
            connect._root(tempfile.gettempdir())

    def test_listing_skips_secrets(self):
        names = [f['path'] for f in connect.list_files(self.root)['files']]
        self.assertIn('a.txt', names)
        self.assertNotIn('.env', names)

    def test_write_and_delete(self):
        root = connect._root(self.root)
        connect.write_text(root, 'sub/b.txt', 'isi')
        self.assertEqual(connect.read_text(root, 'sub/b.txt'), 'isi')
        connect.delete_file(root, 'sub/b.txt')
        self.assertIsNone(connect.read_text(root, 'sub/b.txt'))

    def test_folder_pick_over_relay_needs_the_dialog(self):
        picked = connect.choose_folder
        connect.choose_folder = lambda: None
        try:
            self.assertEqual(connect.dispatch('/folder/pick', {}, relay=True), {'cancelled': True})
        finally:
            connect.choose_folder = picked

    def test_relay_cannot_change_relay(self):
        with self.assertRaises(connect.Refused):
            connect.dispatch('/relay/set', {}, relay=True)

    def test_only_amagi_origins(self):
        self.assertIn('https://chat.astbyte.com', connect.ALLOWED_ORIGINS)
        self.assertNotIn('https://evil.example', connect.ALLOWED_ORIGINS)


if __name__ == '__main__':
    unittest.main()
