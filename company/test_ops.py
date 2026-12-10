import unittest
import tempfile
from pathlib import Path
import sqlite3
from ops import connect,create,submit,attest,close,gaps,REQUIRED,get
A="a"*40
B="b"*40
class Operations(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=str(Path(self.tmp.name)/"ops.db")
        self.db=connect(self.path)
        create(self.db,"m","crypto","owner","verified recovery")
    def tearDown(self):
        self.db.close();self.tmp.cleanup()
    def test_persistence_and_history(self):
        submit(self.db,"m","owner",A);self.db.close();self.db=connect(self.path)
        self.assertEqual(get(self.db,"m")["revision"],A)
        self.assertEqual(self.db.execute("SELECT count(*) FROM event").fetchone()[0],2)
    def test_gate(self):
        submit(self.db,"m","owner",A)
        with self.assertRaises(ValueError): close(self.db,"m","reviewer",A)
        for k in REQUIRED: attest(self.db,"m","reviewer",A,k,"fixture:"+k)
        self.assertEqual(gaps(self.db,"m"),[])
        with self.assertRaises(ValueError): close(self.db,"m","owner",A)
        close(self.db,"m","reviewer",A)
        self.assertEqual(get(self.db,"m")["state"],"closed")
        with self.assertRaises(ValueError): submit(self.db,"m","owner",B)
    def test_stale_evidence(self):
        submit(self.db,"m","owner",A)
        attest(self.db,"m","reviewer",A,"test","fixture:test")
        submit(self.db,"m","owner",B)
        self.assertEqual(set(gaps(self.db,"m")),REQUIRED)
        with self.assertRaises(ValueError): attest(self.db,"m","reviewer",A,"test","stale")
    def test_denial(self):
        with self.assertRaises(ValueError): submit(self.db,"m","other",A)
        with self.assertRaises(ValueError): submit(self.db,"m","owner","main")
        submit(self.db,"m","owner",A)
        with self.assertRaises(ValueError): attest(self.db,"m","owner",A,"test","self")
        with self.assertRaises(ValueError): attest(self.db,"m","reviewer",A,"fake","fixture")
        attest(self.db,"m","reviewer",A,"test","fixture")
        with self.assertRaises(sqlite3.IntegrityError): attest(self.db,"m","reviewer",A,"test","fixture")
        self.assertEqual(self.db.execute("SELECT count(*) FROM evidence").fetchone()[0],1)
if __name__=="__main__": unittest.main()
