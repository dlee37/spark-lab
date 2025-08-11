import pytest
from common.session import build

@pytest.fixture(scope="session")
def spark():
    spark = build(app_name="spark-lab-tests")
    yield spark
    spark.stop()
