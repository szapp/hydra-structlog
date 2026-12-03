"""Example with hydra-zen and pydantic validation."""

import logging
import os
import warnings

from hydra.conf import HydraConf, OverridesConf
from hydra.types import RunMode
from hydra_zen import builds, store, zen
from hydra_zen.third_party.pydantic import pydantic_parser
from pydantic import FutureDate

logger = logging.getLogger(__name__)


def func() -> None:
    warnings.warn("This Python native warning is logged as 'warning'")
    raise ValueError("This exception renders nicely with rich")


@store(
    input_1="2199-12-31",
    name="default",
)
def my_app(input_1: FutureDate, input_2: int = 42) -> None:
    logger.info("Hello %s! With ümlaut! %i", input_1, input_2, extra={"_event": "end"})
    func()


if __name__ == "__main__":
    os.environ.setdefault("VERSION", "0.1.0")
    os.environ.setdefault("ENV", "dev")

    defaults = HydraConf().defaults + [
        {"override job_logging": "structlog"},
        {"override hydra_logging": "structlog"},
    ]
    store(
        HydraConf(
            defaults=defaults,
            mode=RunMode.MULTIRUN,
            overrides=OverridesConf(task=["+input_1=glob(*)", "input_2=21,-5"]),
        )
    )
    store(builds(str, "2040-01-01"), group="input_1", name="a")
    store(builds(str, "2040-12-31"), group="input_1", name="b")
    store.add_to_hydra_store()

    task = zen(my_app, instantiation_wrapper=pydantic_parser)
    task.hydra_main(config_path=".", config_name="default", version_base=None)
