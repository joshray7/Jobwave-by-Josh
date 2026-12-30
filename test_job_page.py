import uuid
import app as app_module


def test_jobs_page_renders_with_mobile_search_overlay():
    app_module.limiter.enabled = False
    client = app_module.app.test_client()
    tag = uuid.uuid4().hex[:8]
    client.post('/register', data={'name': 'Tester', 'username': f'u_{tag}',
                                   'email': f'{tag}@example.com', 'password': 'secret123'})
    with app_module.app.app_context():
        user = app_module.User.query.filter_by(email=f'{tag}@example.com').one()
        user.is_verified = True
        app_module.db.session.commit()
    client.post('/choose-account-type', data={'account_type': 'user'})
    resp = client.get('/jobs')
    assert resp.status_code == 200
    assert 'jw-search-overlay' in resp.get_data(as_text=True)