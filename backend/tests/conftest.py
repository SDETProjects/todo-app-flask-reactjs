import pytest
from flask_jwt_extended import create_access_token
from flaskr import create_app
from flaskr.db import db as _db
from flaskr.models.user_model import UserModel
from flaskr.models.tag_model import TagModel
from flaskr.models.task_model import TaskModel, TaskStatus, TaskPriority


class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = "test-secret-key-for-regression"
    JWT_ACCESS_TOKEN_EXPIRES = False
    API_TITLE = "Test API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.2"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    PROPAGATE_EXCEPTIONS = True


@pytest.fixture
def app():
    _app = create_app(TestConfig)
    with _app.app_context():
        _db.create_all()
        yield _app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def tag(app):
    t = TagModel(name="work")
    _db.session.add(t)
    _db.session.commit()
    return t


@pytest.fixture
def user_a(app):
    u = UserModel(username="user_a", email="user_a@example.com", password="pw")
    _db.session.add(u)
    _db.session.commit()
    return u


@pytest.fixture
def user_b(app):
    u = UserModel(username="user_b", email="user_b@example.com", password="pw")
    _db.session.add(u)
    _db.session.commit()
    return u


@pytest.fixture
def token_a(app, user_a):
    return create_access_token(identity=str(user_a.id))


@pytest.fixture
def token_b(app, user_b):
    return create_access_token(identity=str(user_b.id))


@pytest.fixture
def task_owned_by_a(app, user_a, tag):
    task = TaskModel(
        title="User A Task",
        content="Some content",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        user_id=user_a.id,
        tag_id=tag.id,
    )
    _db.session.add(task)
    _db.session.commit()
    return task
