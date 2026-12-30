from app.core.config import (
    BASE_DIR,
    APP_NAME,
    ENVIRONMENT,
    FSD_PATH,
    DATABASE_PATH,
    TEST_DATABASE_PATH
)

def test_config():
    print("Project root:", BASE_DIR)
    print("Application:", APP_NAME)
    print("Environment:", ENVIRONMENT)
    print("FSD path:", FSD_PATH)
    print("Database:", DATABASE_PATH)
    print("Test database:", TEST_DATABASE_PATH)

    assert FSD_PATH.exists()
    assert FSD_PATH.is_file()