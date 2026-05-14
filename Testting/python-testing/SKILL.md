---
name: python-testing
description: >
  使用Python的 pytest 测试实践，在编写或改进 Python 测试时使用包括夹具（fixture）、参数化、模拟（mocking）、覆盖率分析、异步测试和测试组织。
metadata:
  origin: ECC
  globs: ["**/*.py", "**/*.pyi"]
---
# Python 测试

> 本技能是使用 pytest 作为主要测试框架的全面 Python 测试模式。

### 基本测试结构

```python
def test_user_creation():
    """Test that a user can be created with valid data"""
    user = User(name="Alice", email="alice@example.com")
    
    assert user.name == "Alice"
    assert user.email == "alice@example.com"
    assert user.is_active is True
```

### 测试发现

pytest 按照以下约定自动发现测试：
- 文件：`test_*.py` 或 `*_test.py`
- 函数：`test_*`
- 类：`Test*`（不含 `__init__`）
- 方法：`test_*`

## 夹具（Fixtures）

夹具提供可重用的测试设置和清理：

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def db_session():
    """Provide a database session for tests"""
    engine = create_engine("sqlite:///:memory:")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Setup
    Base.metadata.create_all(engine)
    
    yield session
    
    # Teardown
    session.close()

def test_user_repository(db_session):
    """Test using the db_session fixture"""
    repo = UserRepository(db_session)
    user = repo.create(name="Alice", email="alice@example.com")
    
    assert user.id is not None
```

### 夹具作用域

```python
@pytest.fixture(scope="function")  # 默认：每个测试
def user():
    return User(name="Alice")

@pytest.fixture(scope="class")  # 每个测试类
def database():
    db = Database()
    db.connect()
    yield db
    db.disconnect()

@pytest.fixture(scope="module")  # 每个模块
def app():
    return create_app()

@pytest.fixture(scope="session")  # 每个测试会话一次
def config():
    return load_config()
```

### 夹具依赖

```python
@pytest.fixture
def database():
    db = Database()
    db.connect()
    yield db
    db.disconnect()

@pytest.fixture
def user_repository(database):
    """Fixture that depends on database fixture"""
    return UserRepository(database)

def test_create_user(user_repository):
    user = user_repository.create(name="Alice")
    assert user.id is not None
```

## 参数化

使用 `@pytest.mark.parametrize` 测试多个输入：

```python
import pytest

@pytest.mark.parametrize("email,expected", [
    ("user@example.com", True),
    ("invalid-email", False),
    ("", False),
    ("user@", False),
    ("@example.com", False),
])
def test_email_validation(email, expected):
    result = validate_email(email)
    assert result == expected
```

### 多个参数

```python
@pytest.mark.parametrize("name,age,valid", [
    ("Alice", 25, True),
    ("Bob", 17, False),
    ("", 25, False),
    ("Charlie", -1, False),
])
def test_user_validation(name, age, valid):
    result = validate_user(name, age)
    assert result == valid
```

### 带 ID 的参数化

```python
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("world", "WORLD"),
], ids=["lowercase", "another_lowercase"])
def test_uppercase(input, expected):
    assert input.upper() == expected
```

## 测试标记

使用标记进行测试分类和选择性执行：

```python
import pytest

@pytest.mark.unit
def test_calculate_total():
    """Fast unit test"""
    assert calculate_total([1, 2, 3]) == 6

@pytest.mark.integration
def test_database_connection():
    """Slower integration test"""
    db = Database()
    assert db.connect() is True

@pytest.mark.slow
def test_large_dataset():
    """Very slow test"""
    process_million_records()

@pytest.mark.skip(reason="Not implemented yet")
def test_future_feature():
    pass

@pytest.mark.skipif(sys.version_info < (3, 10), reason="Requires Python 3.10+")
def test_new_syntax():
    pass
```

**运行特定标记：**
```bash
pytest -m unit              # 仅运行单元测试
pytest -m "not slow"        # 跳过慢速测试
pytest -m "unit or integration"  # 运行单元或集成测试
```

## 模拟（Mocking）

### 使用 unittest.mock

```python
from unittest.mock import Mock, patch, MagicMock

def test_user_service_with_mock():
    """Test with mock repository"""
    mock_repo = Mock()
    mock_repo.find_by_id.return_value = User(id="1", name="Alice")
    
    service = UserService(mock_repo)
    user = service.get_user("1")
    
    assert user.name == "Alice"
    mock_repo.find_by_id.assert_called_once_with("1")

@patch('myapp.services.EmailService')
def test_send_notification(mock_email_service):
    """Test with patched dependency"""
    service = NotificationService()
    service.send("user@example.com", "Hello")
    
    mock_email_service.send.assert_called_once()
```

### pytest-mock 插件

```python
def test_with_mocker(mocker):
    """Using pytest-mock plugin"""
    mock_repo = mocker.Mock()
    mock_repo.find_by_id.return_value = User(id="1", name="Alice")
    
    service = UserService(mock_repo)
    user = service.get_user("1")
    
    assert user.name == "Alice"
```

## 覆盖率分析

### 基本覆盖率

```bash
pytest --cov=src --cov-report=term-missing
```

### HTML 覆盖率报告

```bash
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

### 覆盖率配置

```ini
# pytest.ini or pyproject.toml
[tool.pytest.ini_options]
addopts = """
    --cov=src
    --cov-report=term-missing
    --cov-report=html
    --cov-fail-under=80
"""
```

### 分支覆盖率

```bash
pytest --cov=src --cov-branch
```

## 异步测试

### 测试异步函数

```python
import pytest

@pytest.mark.asyncio
async def test_async_fetch_user():
    """Test async function"""
    user = await fetch_user("1")
    assert user.name == "Alice"

@pytest.fixture
async def async_client():
    """Async fixture"""
    client = AsyncClient()
    await client.connect()
    yield client
    await client.disconnect()

@pytest.mark.asyncio
async def test_with_async_fixture(async_client):
    result = await async_client.get("/users/1")
    assert result.status == 200
```

## 测试组织

### 目录结构

```
tests/
├── unit/
│   ├── test_models.py
│   ├── test_services.py
│   └── test_utils.py
├── integration/
│   ├── test_database.py
│   └── test_api.py
├── conftest.py          # 共享夹具
└── pytest.ini           # 配置
```

### conftest.py

```python
# tests/conftest.py
import pytest

@pytest.fixture(scope="session")
def app():
    """Application fixture available to all tests"""
    return create_app()

@pytest.fixture
def client(app):
    """Test client fixture"""
    return app.test_client()

def pytest_configure(config):
    """Register custom markers"""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow tests")
```

## 断言

### 基本断言

```python
def test_assertions():
    assert value == expected
    assert value != other
    assert value > 0
    assert value in collection
    assert isinstance(value, str)
```

### pytest 断言及更好的错误信息

```python
def test_with_context():
    """pytest provides detailed assertion introspection"""
    result = calculate_total([1, 2, 3])
    expected = 6
    
    # pytest shows: assert 5 == 6
    assert result == expected
```

### 自定义断言消息

```python
def test_with_message():
    result = process_data(input_data)
    assert result.is_valid, f"Expected valid result, got errors: {result.errors}"
```

### 近似比较

```python
import pytest

def test_float_comparison():
    result = 0.1 + 0.2
    assert result == pytest.approx(0.3)
    
    # 带容差
    assert result == pytest.approx(0.3, abs=1e-9)
```

## 异常测试

```python
import pytest

def test_raises_exception():
    """Test that function raises expected exception"""
    with pytest.raises(ValueError):
        validate_age(-1)

def test_exception_message():
    """Test exception message"""
    with pytest.raises(ValueError, match="Age must be positive"):
        validate_age(-1)

def test_exception_details():
    """Capture and inspect exception"""
    with pytest.raises(ValidationError) as exc_info:
        validate_user(name="", age=-1)
    
    assert "name" in exc_info.value.errors
    assert "age" in exc_info.value.errors
```

## 测试辅助函数

```python
# tests/helpers.py
def assert_user_equal(actual, expected):
    """Custom assertion helper"""
    assert actual.id == expected.id
    assert actual.name == expected.name
    assert actual.email == expected.email

def create_test_user(**kwargs):
    """Test data factory"""
    defaults = {
        "name": "Test User",
        "email": "test@example.com",
        "age": 25,
    }
    defaults.update(kwargs)
    return User(**defaults)
```

## 基于属性的测试

使用 `hypothesis` 进行基于属性的测试：

```python
from hypothesis import given, strategies as st

@given(st.integers(), st.integers())
def test_addition_commutative(a, b):
    """Test that addition is commutative"""
    assert a + b == b + a

@given(st.lists(st.integers()))
def test_sort_idempotent(lst):
    """Test that sorting twice gives same result"""
    sorted_once = sorted(lst)
    sorted_twice = sorted(sorted_once)
    assert sorted_once == sorted_twice
```

## 最佳实践

1. **每个测试一个断言**（尽可能）
2. **使用描述性测试名称** - 描述测试的内容
3. **Arrange-Act-Assert 模式** - 清晰的测试结构
4. **使用夹具进行设置** - 避免重复
5. **模拟外部依赖** - 保持测试快速和隔离
6. **测试边界情况** - 空输入、None、边界值
7. **使用参数化** - 高效测试多个场景
8. **保持测试独立** - 测试间不共享状态

## 运行测试

```bash
# 运行所有测试
pytest

# 运行指定文件
pytest tests/test_user.py

# 运行指定测试
pytest tests/test_user.py::test_create_user

# 带详细输出运行
pytest -v

# 禁用输出捕获
pytest -s

# 并行运行（需要 pytest-xdist）
pytest -n auto

# 仅运行上次失败的测试
pytest --lf

# 优先运行失败的测试
pytest --ff
```

## 何时使用本技能

- 编写新的 Python 测试
- 提高测试覆盖率
- 搭建 pytest 基础设施
- 调试不稳定的测试
- 实施集成测试
- 测试异步 Python 代码
