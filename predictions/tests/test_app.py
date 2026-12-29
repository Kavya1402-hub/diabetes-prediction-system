import uuid
from unittest import mock, skipUnless
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from blockchain import chain
from ml import predict as ml
from predictions.crypto import decrypt, encrypt
from predictions.forms import TestForm
from predictions.models import Record

PW = "Str0ng-pass-phrase!"
VALUES = dict(pregnancies=2, glucose=120, blood_pressure=70, bmi=28, pedigree=0.4, age=35)
FAKE = dict(probability=40.0, risk="Moderate", result="Diabetes not indicated")

class AppTests(TestCase):
    def signup(self, email="a@example.com"):
        return self.client.post("/signup/", {"name": "Test", "email": email, "password1": PW, "password2": PW})

    def make(self, state="verified"):
        for target, value in [("ml.predict.predict", FAKE), ("blockchain.chain.register", "0xabc"),
                              ("blockchain.chain.status", state)]:
            p = mock.patch(target, return_value=value)
            p.start()
            self.addCleanup(p.stop)
        self.client.post("/predict/", VALUES)
        return Record.objects.get()

    def test_signup_duplicate_logout_login(self):
        cache.clear()
        self.assertRedirects(self.signup(), "/dashboard/")
        self.client.post("/logout/")
        self.assertContains(self.signup("A@example.com"), "already exists")
        bad = self.client.post("/login/", {"username": "a@example.com", "password": "wrong"})
        self.assertEqual(bad.status_code, 200)
        self.assertRedirects(self.client.post("/login/", {"username": "a@example.com", "password": PW}), "/dashboard/")

    def test_validation_and_encryption(self):
        self.assertFalse(TestForm({**VALUES, "glucose": 9999}).is_valid())
        blob = encrypt({"x": 1}, 1)
        self.assertEqual(decrypt(blob, 1), {"x": 1})
        with self.assertRaises(Exception):
            decrypt(blob, 2)

    def test_report_authorization_and_tamper(self):
        self.signup()
        r = self.make()
        self.assertEqual(self.client.get(f"/report/{r.id}/")["Content-Type"], "application/pdf")
        Record.objects.update(data_enc=bytes(r.data_enc)[:-1] + b"!")
        self.assertEqual(self.client.get(f"/report/{r.id}/").status_code, 409)
        self.client.logout()
        self.assertEqual(self.client.get(f"/report/{r.id}/").status_code, 302)
        self.signup("b@example.com")
        self.assertEqual(self.client.get(f"/report/{r.id}/").status_code, 404)

    @skipUnless(ml.MODEL.exists(), "train the model first")
    def test_inference(self):
        self.assertTrue(0 <= ml.predict(VALUES)["probability"] <= 100)

    def test_chain(self):
        rid = uuid.uuid4()
        if not chain.register(rid, b"data"):
            self.assertNotEqual(chain.status(rid, b"data"), "verified")
            self.skipTest("local blockchain not running")
        self.assertEqual(chain.status(rid, b"data"), "verified")
        self.assertEqual(chain.status(rid, b"changed"), "altered")
