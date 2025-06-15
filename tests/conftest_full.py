import os
import tempfile
import pytest
from app import create_app, db
from app.models import User, Role, Post, Comment
from config import config


@pytest.fixture(scope='session')
def app():
    """Create and configure a new app instance for each test session."""
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'WTF_CSRF_ENABLED': False,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SERVER_NAME': 'localhost:5000',
    })
    
    with app.app_context():
        yield app


@pytest.fixture(scope='function')
def _db(app):
    """Create a new database for each test function."""
    with app.app_context():
        db.create_all()
        yield db
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def session(_db):
    """Creates a new database session for a test."""
    connection = _db.engine.connect()
    transaction = connection.begin()

    options = dict(bind=connection, binds={})
    session = _db.create_scoped_session(options=options)

    _db.session = session

    yield session

    transaction.rollback()
    connection.close()
    session.remove()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def auth_client(client, user):
    """A test client that is logged in."""
    with client:
        client.post('/auth/login', data={
            'email': user.email,
            'password': 'testpassword'
        })
    return client


@pytest.fixture
def temp_dir():
    """Create a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def mock_config(monkeypatch):
    """Mock configuration values."""
    def _mock_config(key, value):
        monkeypatch.setattr(f'config.Config.{key}', value)
    return _mock_config


@pytest.fixture
def user(_db):
    """Create a test user."""
    user = User(
        email='test@example.com',
        username='testuser',
        password='testpassword',
        confirmed=True
    )
    _db.session.add(user)
    _db.session.commit()
    return user


@pytest.fixture
def admin_user(_db):
    """Create a test admin user."""
    admin_role = Role.query.filter_by(name='Administrator').first()
    if not admin_role:
        admin_role = Role(name='Administrator', permissions=0xff)
        _db.session.add(admin_role)
    
    admin = User(
        email='admin@example.com',
        username='admin',
        password='adminpassword',
        role=admin_role,
        confirmed=True
    )
    _db.session.add(admin)
    _db.session.commit()
    return admin


@pytest.fixture
def post(_db, user):
    """Create a test post."""
    post = Post(
        title='Test Post',
        body='This is a test post body.',
        author=user
    )
    _db.session.add(post)
    _db.session.commit()
    return post


@pytest.fixture
def comment(_db, user, post):
    """Create a test comment."""
    comment = Comment(
        body='This is a test comment.',
        author=user,
        post=post
    )
    _db.session.add(comment)
    _db.session.commit()
    return comment


@pytest.fixture(autouse=True)
def reset_environment(monkeypatch):
    """Reset environment variables for each test."""
    monkeypatch.setenv('FLASK_CONFIG', 'testing')
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///:memory:')


@pytest.fixture
def captured_templates(app):
    """Capture templates and their context during rendering."""
    recorded = []
    
    def record(sender, template, context, **extra):
        recorded.append((template, context))
    
    from flask import template_rendered
    template_rendered.connect(record, app)
    
    try:
        yield recorded
    finally:
        template_rendered.disconnect(record, app)


@pytest.fixture
def mock_mail(mocker):
    """Mock email sending."""
    return mocker.patch('app.email.send_email')


class AuthActions:
    """Helper class for authentication actions."""
    
    def __init__(self, client):
        self._client = client

    def login(self, email='test@example.com', password='testpassword'):
        return self._client.post(
            '/auth/login',
            data={'email': email, 'password': password}
        )

    def logout(self):
        return self._client.get('/auth/logout')


@pytest.fixture
def auth(client):
    """Authentication helper."""
    return AuthActions(client)