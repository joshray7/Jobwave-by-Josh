import mailer


def test_password_reset_sends_a_dict(monkeypatch):
    sent = []

    class FakeEmails:
        @staticmethod
        def send(params):
            sent.append(params)

    class FakeClient:
        Emails = FakeEmails

    monkeypatch.setattr(mailer, "get_client", lambda: FakeClient)
    mailer.send_password_reset("a@example.com", "https://example.com/reset", "Ada")

    assert sent[0]["to"] == ["a@example.com"]