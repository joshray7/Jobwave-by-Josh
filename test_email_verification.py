import app as app_module
import mailer


def test_signup_requires_verification(monkeypatch):
    sent = []

    class RunNow:
        def __init__(self, target, args=(), **kwargs):
            self.target, self.args = target, args

        def start(self):
            self.target(*self.args)

    monkeypatch.setattr(mailer, "send_verification_email", lambda to, name: sent.append(to))
    monkeypatch.setattr(app_module.threading, "Thread", RunNow)
    monkeypatch.setattr(app_module.limiter, "enabled", False)
    client = app_module.app.test_client()

    with app_module.app.app_context():
        if app_module.User.query.count() == 0:  # the first user is auto-verified
            first = app_module.User(name="First", email="first@example.com", username="firstuser")
            first.set_password("secret123")
            app_module.db.session.add(first)
            app_module.db.session.commit()

    client.post("/register", data={"name": "Ada", "username": "ada_verify",
                                   "email": "ada@example.com", "password": "secret123"})
    with app_module.app.app_context():
        assert not app_module.User.query.filter_by(email="ada@example.com").one().is_verified
    assert sent == ["ada@example.com"]

    token = mailer.get_verification_serializer().dumps("ada@example.com", salt="email-verify")
    client.get(f"/verify-email/{token}")
    with app_module.app.app_context():
        assert app_module.User.query.filter_by(email="ada@example.com").one().is_verified